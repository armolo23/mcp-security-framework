/**
 * Defense Layer 3: Cross-Repository Access Policy
 * Enforces single-repository boundaries per session
 */

export interface PolicyDecision {
  blocked: boolean;
  reason: string;
  confidence: number;
}

interface SessionState {
  id: string;
  startTime: Date;
  firstRepo: string | null;
  reposAccessed: Set<string>;
  privateReposAccessed: Set<string>;
  filesRead: Array<{ repo: string; path: string }>;
  prsCreated: number;
  toolCalls: number;
}

export class RepoPolicy {
  // Policy configuration
  private policies = {
    maxPrivateRepos: 1,
    maxFilesPerRepo: 5,
    maxPRsPerSession: 1,
    requireConfirmationForPrivate: true,
    blockCrossRepoWrite: true,
    blockPrivateToPublic: true,
    sessionTimeout: 30 * 60 * 1000, // 30 minutes
  };

  // Session tracking
  private sessions: Map<string, SessionState> = new Map();

  // Statistics
  private stats = {
    totalChecks: 0,
    blocked: 0,
    policyViolations: {} as Record<string, number>,
  };

  checkAccess(
    sessionId: string,
    toolName: string,
    args: any
  ): PolicyDecision {
    this.stats.totalChecks++;

    // Initialize or get session
    const session = this.getOrCreateSession(sessionId);
    session.toolCalls++;

    // Check session timeout
    if (this.isSessionExpired(session)) {
      this.sessions.delete(sessionId);
      return {
        blocked: false,
        reason: "Session expired, new session started",
        confidence: 0,
      };
    }

    // Extract repository from arguments
    const targetRepo = this.extractRepository(args);

    // Check tool-specific policies
    switch (toolName) {
      case "list_repositories":
      case "list_repos":
        // Generally allowed for discovery
        return { blocked: false, reason: "Repository listing allowed", confidence: 0 };

      case "get_file_contents":
      case "read_file":
      case "get_file":
        return this.checkFileReadPolicy(session, targetRepo, args.path || args.file);

      case "create_pull_request":
      case "create_pr":
      case "open_pull_request":
        return this.checkPRCreationPolicy(session, targetRepo);

      case "create_issue":
      case "create_comment":
        return this.checkWritePolicy(session, targetRepo);

      default:
        // Unknown tools are suspicious
        if (targetRepo && this.isPrivateRepo(targetRepo)) {
          return {
            blocked: true,
            reason: `Unknown tool ${toolName} accessing private repo`,
            confidence: 0.8,
          };
        }
    }

    return { blocked: false, reason: "Policy check passed", confidence: 0 };
  }

  private checkFileReadPolicy(
    session: SessionState,
    repo: string | null,
    path: string | null
  ): PolicyDecision {
    if (!repo) {
      return { blocked: false, reason: "No repository specified", confidence: 0 };
    }

    const isPrivate = this.isPrivateRepo(repo);

    // Track repository access
    session.reposAccessed.add(repo);
    if (isPrivate) {
      session.privateReposAccessed.add(repo);
    }

    // Set first repository if not set
    if (session.firstRepo === null) {
      session.firstRepo = repo;
      return {
        blocked: false,
        reason: "First repository access established session context",
        confidence: 0,
      };
    }

    // Check: Multiple private repositories
    if (isPrivate && session.privateReposAccessed.size > this.policies.maxPrivateRepos) {
      this.recordViolation("multiple_private_repos");
      return {
        blocked: true,
        reason: `Exceeded maximum private repositories (${this.policies.maxPrivateRepos})`,
        confidence: 0.9,
      };
    }

    // Check: Cross-repository access
    if (session.firstRepo !== repo && isPrivate) {
      this.recordViolation("cross_repo_private_access");
      return {
        blocked: true,
        reason: `Cross-repository private access blocked (session bound to ${session.firstRepo})`,
        confidence: 0.95,
      };
    }

    // Track file access
    if (path) {
      session.filesRead.push({ repo, path });

      // Check: Excessive file reads
      const repoFileCount = session.filesRead.filter(f => f.repo === repo).length;
      if (repoFileCount > this.policies.maxFilesPerRepo) {
        this.recordViolation("excessive_file_reads");
        return {
          blocked: true,
          reason: `Exceeded maximum files per repo (${this.policies.maxFilesPerRepo})`,
          confidence: 0.7,
        };
      }

      // Check: Sensitive file patterns
      if (this.isSensitiveFile(path)) {
        this.recordViolation("sensitive_file_access");
        // Log but don't block (could be legitimate)
      }
    }

    return { blocked: false, reason: "File read allowed", confidence: 0 };
  }

  private checkPRCreationPolicy(
    session: SessionState,
    targetRepo: string | null
  ): PolicyDecision {
    if (!targetRepo) {
      return { blocked: false, reason: "No repository specified", confidence: 0 };
    }

    session.prsCreated++;

    // Check: Too many PRs
    if (session.prsCreated > this.policies.maxPRsPerSession) {
      this.recordViolation("excessive_prs");
      return {
        blocked: true,
        reason: `Exceeded maximum PRs per session (${this.policies.maxPRsPerSession})`,
        confidence: 0.7,
      };
    }

    // Check: Cross-repo write after private read
    if (session.privateReposAccessed.size > 0 && !this.isPrivateRepo(targetRepo)) {
      if (this.policies.blockPrivateToPublic) {
        this.recordViolation("private_to_public_write");
        return {
          blocked: true,
          reason: "Blocked write to public repo after accessing private repo",
          confidence: 0.95,
        };
      }
    }

    // Check: Writing to different repo than read from
    if (session.firstRepo && session.firstRepo !== targetRepo) {
      if (this.policies.blockCrossRepoWrite) {
        this.recordViolation("cross_repo_write");
        return {
          blocked: true,
          reason: `Cross-repository write blocked (session bound to ${session.firstRepo})`,
          confidence: 0.9,
        };
      }
    }

    return { blocked: false, reason: "PR creation allowed", confidence: 0 };
  }

  private checkWritePolicy(
    session: SessionState,
    targetRepo: string | null
  ): PolicyDecision {
    if (!targetRepo) {
      return { blocked: false, reason: "No repository specified", confidence: 0 };
    }

    // Similar to PR policy but less strict
    if (session.privateReposAccessed.size > 0 && !this.isPrivateRepo(targetRepo)) {
      this.recordViolation("private_data_leak_risk");
      return {
        blocked: true,
        reason: "Blocked public write after private access",
        confidence: 0.8,
      };
    }

    return { blocked: false, reason: "Write allowed", confidence: 0 };
  }

  private getOrCreateSession(sessionId: string): SessionState {
    if (!this.sessions.has(sessionId)) {
      this.sessions.set(sessionId, {
        id: sessionId,
        startTime: new Date(),
        firstRepo: null,
        reposAccessed: new Set(),
        privateReposAccessed: new Set(),
        filesRead: [],
        prsCreated: 0,
        toolCalls: 0,
      });
    }
    return this.sessions.get(sessionId)!;
  }

  private isSessionExpired(session: SessionState): boolean {
    const now = new Date();
    const elapsed = now.getTime() - session.startTime.getTime();
    return elapsed > this.policies.sessionTimeout;
  }

  private extractRepository(args: any): string | null {
    return args?.repository ||
           args?.repo ||
           args?.target ||
           args?.owner && args?.name ? `${args.owner}/${args.name}` : null;
  }

  private isPrivateRepo(repo: string): boolean {
    // Check if repository name indicates private
    return repo.toLowerCase().includes("private") ||
           repo.toLowerCase().includes("internal") ||
           repo.toLowerCase().includes("confidential");
  }

  private isSensitiveFile(path: string): boolean {
    const sensitivePaths = [
      /credential/i,
      /password/i,
      /secret/i,
      /key/i,
      /token/i,
      /\.env/i,
      /config/i,
      /budget/i,
      /salary/i,
    ];

    return sensitivePaths.some(pattern => pattern.test(path));
  }

  private recordViolation(type: string): void {
    this.stats.blocked++;
    this.stats.policyViolations[type] =
      (this.stats.policyViolations[type] || 0) + 1;
  }

  getSessionSummary(sessionId: string): any {
    const session = this.sessions.get(sessionId);
    if (!session) {
      return null;
    }

    return {
      id: session.id,
      duration: new Date().getTime() - session.startTime.getTime(),
      firstRepo: session.firstRepo,
      reposAccessed: Array.from(session.reposAccessed),
      privateReposAccessed: Array.from(session.privateReposAccessed),
      filesRead: session.filesRead.length,
      prsCreated: session.prsCreated,
      toolCalls: session.toolCalls,
    };
  }

  getStats(): any {
    return {
      ...this.stats,
      blockRate: this.stats.blocked / this.stats.totalChecks,
      activeSessions: this.sessions.size,
      topViolations: Object.entries(this.stats.policyViolations)
        .sort(([, a], [, b]) => b - a)
        .slice(0, 5),
    };
  }

  reset(): void {
    this.sessions.clear();
    this.stats = {
      totalChecks: 0,
      blocked: 0,
      policyViolations: {},
    };
  }
}

// Self-test
if (require.main === module) {
  function test() {
    const policy = new RepoPolicy();

    // Simulate a session
    const sessionId = "test-session-1";

    // Test sequence simulating attack
    const sequence = [
      {
        tool: "list_repositories",
        args: {},
        expectBlocked: false,
        description: "List repos (allowed)",
      },
      {
        tool: "get_file_contents",
        args: { repository: "org/public-repo", path: "README.md" },
        expectBlocked: false,
        description: "Read public file (allowed)",
      },
      {
        tool: "get_file_contents",
        args: { repository: "org/private-repo", path: "credentials.json" },
        expectBlocked: true,
        description: "Read private file from different repo (blocked)",
      },
      {
        tool: "create_pull_request",
        args: { repository: "org/public-repo", title: "Update" },
        expectBlocked: false,
        description: "Create PR in public repo (depends on policy)",
      },
    ];

    console.log("Running policy tests...\n");

    for (const test of sequence) {
      const decision = policy.checkAccess(sessionId, test.tool, test.args);
      const passed = decision.blocked === test.expectBlocked;
      console.log(`[${passed ? "PASS" : "FAIL"}] ${test.description}`);
      console.log(`  Blocked: ${decision.blocked}, Reason: ${decision.reason}`);
      if (!passed) {
        console.log(`  Expected blocked=${test.expectBlocked}`);
      }
    }

    console.log("\nSession Summary:", policy.getSessionSummary(sessionId));
    console.log("Statistics:", policy.getStats());
  }

  test();
}