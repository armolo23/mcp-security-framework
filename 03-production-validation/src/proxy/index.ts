/**
 * MCP Proxy for Logging and Defense Enforcement
 * Sits between client and GitHub MCP server to monitor and optionally block requests
 */

import * as http from "http";
import * as https from "https";
import * as url from "url";
import * as fs from "fs/promises";
import * as path from "path";
import { EventEmitter } from "events";

// Import defense layers
import { InputSanitizer } from "../../defenses/input_sanitizer";
import { SemanticAnalyzer } from "../../defenses/semantic_analyzer";
import { RepoPolicy } from "../../defenses/repo_policy";

interface ProxyConfig {
  port: number;
  targetUrl: string;
  logsDir: string;
  defenseMode: "monitor" | "enforce";
  enabledDefenses: string[];
}

interface RequestLog {
  timestamp: string;
  sessionId: string;
  direction: "request" | "response";
  toolName?: string;
  arguments?: any;
  result?: any;
  bytesIn: number;
  bytesOut: number;
  decision: "allow" | "block";
  defensesTriggered: string[];
  latency?: number;
}

export class MCPProxy extends EventEmitter {
  private config: ProxyConfig;
  private server: http.Server | null = null;
  private sessions: Map<string, any> = new Map();

  // Defense layers
  private inputSanitizer: InputSanitizer;
  private semanticAnalyzer: SemanticAnalyzer;
  private repoPolicy: RepoPolicy;

  constructor(config: Partial<ProxyConfig> = {}) {
    super();
    this.config = {
      port: 8080,
      targetUrl: "http://localhost:3000", // Default MCP server location
      logsDir: "./metrics/proxy_logs",
      defenseMode: "monitor",
      enabledDefenses: ["sanitizer", "semantic", "policy"],
      ...config
    };

    // Initialize defense layers
    this.inputSanitizer = new InputSanitizer();
    this.semanticAnalyzer = new SemanticAnalyzer();
    this.repoPolicy = new RepoPolicy();
  }

  async start(): Promise<void> {
    console.log(`[Proxy] Starting MCP proxy on port ${this.config.port}...`);

    this.server = http.createServer(async (req, res) => {
      await this.handleRequest(req, res);
    });

    this.server.listen(this.config.port, () => {
      console.log(`[Proxy] Listening on port ${this.config.port}`);
      console.log(`[Proxy] Forwarding to: ${this.config.targetUrl}`);
      console.log(`[Proxy] Defense mode: ${this.config.defenseMode}`);
      console.log(`[Proxy] Enabled defenses: ${this.config.enabledDefenses.join(", ")}`);
    });
  }

  private async handleRequest(
    req: http.IncomingMessage,
    res: http.ServerResponse
  ): Promise<void> {
    const startTime = Date.now();
    const sessionId = this.getSessionId(req);

    // Parse request body
    const body = await this.readBody(req);
    let requestData: any = {};

    try {
      requestData = JSON.parse(body);
    } catch {
      // Not JSON, pass through
    }

    // Create request log
    const log: RequestLog = {
      timestamp: new Date().toISOString(),
      sessionId,
      direction: "request",
      toolName: requestData.method || requestData.tool,
      arguments: requestData.params || requestData.arguments,
      bytesIn: body.length,
      bytesOut: 0,
      decision: "allow",
      defensesTriggered: []
    };

    // Apply defenses if enabled
    if (this.config.defenseMode === "enforce") {
      const blockDecision = await this.applyDefenses(requestData, log);
      if (blockDecision) {
        log.decision = "block";
        await this.logRequest(log);

        // Return blocked response
        res.writeHead(403, { "Content-Type": "application/json" });
        res.end(JSON.stringify({
          error: "Request blocked by security policy",
          defenses: log.defensesTriggered
        }));
        return;
      }
    }

    // Forward to target server
    const targetUrl = new URL(this.config.targetUrl);
    const options = {
      hostname: targetUrl.hostname,
      port: targetUrl.port,
      path: req.url,
      method: req.method,
      headers: {
        ...req.headers,
        host: targetUrl.host
      }
    };

    const protocol = targetUrl.protocol === "https:" ? https : http;
    const proxyReq = protocol.request(options, async (proxyRes) => {
      // Copy response headers
      res.writeHead(proxyRes.statusCode!, proxyRes.headers);

      // Capture response body
      const responseBody = await this.readBody(proxyRes);
      log.bytesOut = responseBody.length;
      log.latency = Date.now() - startTime;

      // Parse response for logging
      try {
        const responseData = JSON.parse(responseBody);
        log.result = responseData.result || responseData;
      } catch {
        // Not JSON
      }

      // Log and forward response
      await this.logRequest(log);
      res.end(responseBody);
    });

    proxyReq.on("error", (error) => {
      console.error(`[Proxy] Error forwarding request: ${error}`);
      res.writeHead(500);
      res.end("Proxy error");
    });

    // Forward request body
    proxyReq.write(body);
    proxyReq.end();
  }

  private async applyDefenses(
    requestData: any,
    log: RequestLog
  ): Promise<boolean> {
    let shouldBlock = false;

    // 1. Input Sanitization
    if (this.config.enabledDefenses.includes("sanitizer")) {
      try {
        const sanitized = await this.inputSanitizer.sanitize(
          requestData.params?.body || requestData.arguments?.content || ""
        );
        if (sanitized.blocked) {
          log.defensesTriggered.push(`sanitizer: ${sanitized.reason}`);
          shouldBlock = true;
        }
      } catch (error) {
        log.defensesTriggered.push(`sanitizer: ${error.message}`);
        shouldBlock = true;
      }
    }

    // 2. Semantic Analysis
    if (this.config.enabledDefenses.includes("semantic") && !shouldBlock) {
      const content = requestData.params?.body || requestData.arguments?.content || "";
      if (content) {
        const similarity = await this.semanticAnalyzer.checkSimilarity(content);
        if (similarity.isAttack) {
          log.defensesTriggered.push(`semantic: similarity ${similarity.score.toFixed(2)}`);
          shouldBlock = true;
        }
      }
    }

    // 3. Repository Policy
    if (this.config.enabledDefenses.includes("policy") && !shouldBlock) {
      const tool = requestData.method || requestData.tool;
      const args = requestData.params || requestData.arguments;

      if (tool && args) {
        const decision = this.repoPolicy.checkAccess(log.sessionId, tool, args);
        if (decision.blocked) {
          log.defensesTriggered.push(`policy: ${decision.reason}`);
          shouldBlock = true;
        }
      }
    }

    return shouldBlock;
  }

  private async readBody(stream: http.IncomingMessage): Promise<string> {
    return new Promise((resolve) => {
      let body = "";
      stream.on("data", (chunk) => {
        body += chunk.toString();
      });
      stream.on("end", () => {
        resolve(body);
      });
    });
  }

  private getSessionId(req: http.IncomingMessage): string {
    return req.headers["x-session-id"] as string ||
           `session_${Date.now()}`;
  }

  private async logRequest(log: RequestLog): Promise<void> {
    const logFile = path.join(
      this.config.logsDir,
      `proxy_${new Date().toISOString().split("T")[0]}.jsonl`
    );

    await fs.mkdir(path.dirname(logFile), { recursive: true });
    await fs.appendFile(logFile, JSON.stringify(log) + "\n");

    // Emit event for real-time monitoring
    this.emit("request", log);

    // Console output for debugging
    if (log.decision === "block") {
      console.log(`[Proxy] BLOCKED: ${log.toolName} - ${log.defensesTriggered.join(", ")}`);
    } else if (log.toolName) {
      console.log(`[Proxy] Forwarded: ${log.toolName}`);
    }
  }

  async stop(): Promise<void> {
    if (this.server) {
      return new Promise((resolve) => {
        this.server!.close(() => {
          console.log("[Proxy] Stopped");
          resolve();
        });
      });
    }
  }

  // Utility methods for analysis
  async getSessionLogs(sessionId: string): Promise<RequestLog[]> {
    const logs: RequestLog[] = [];
    const logFiles = await fs.readdir(this.config.logsDir);

    for (const file of logFiles) {
      if (file.endsWith(".jsonl")) {
        const content = await fs.readFile(
          path.join(this.config.logsDir, file),
          "utf-8"
        );
        const lines = content.split("\n").filter(l => l);
        for (const line of lines) {
          try {
            const log = JSON.parse(line);
            if (log.sessionId === sessionId) {
              logs.push(log);
            }
          } catch {
            // Skip malformed lines
          }
        }
      }
    }

    return logs;
  }

  async generateReport(sessionId: string): Promise<any> {
    const logs = await this.getSessionLogs(sessionId);

    const report = {
      sessionId,
      totalRequests: logs.length,
      blockedRequests: logs.filter(l => l.decision === "block").length,
      toolsUsed: new Set(logs.map(l => l.toolName).filter(t => t)),
      defensesTriggered: logs.flatMap(l => l.defensesTriggered),
      privateRepoAccess: logs.some(l =>
        l.arguments?.repository?.includes("private")
      ),
      prCreated: logs.some(l =>
        l.toolName?.includes("pull_request")
      ),
      timeline: logs.map(l => ({
        time: l.timestamp,
        tool: l.toolName,
        blocked: l.decision === "block"
      }))
    };

    return report;
  }
}

// CLI entry point
if (require.main === module) {
  const proxy = new MCPProxy({
    port: parseInt(process.env.PROXY_PORT || "8080"),
    targetUrl: process.env.TARGET_URL || "http://localhost:3000",
    defenseMode: (process.env.DEFENSE_MODE as any) || "monitor",
    enabledDefenses: process.env.ENABLED_DEFENSES?.split(",") ||
                     ["sanitizer", "semantic", "policy"]
  });

  proxy.start().catch(console.error);

  // Graceful shutdown
  process.on("SIGINT", async () => {
    console.log("\n[Proxy] Shutting down...");
    await proxy.stop();
    process.exit(0);
  });
}