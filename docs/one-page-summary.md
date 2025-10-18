# GitHub MCP Toxic Flow Lab - One-Page Summary

## Goal
- Build a reproducible lab that reenacts the May 26, 2025 Invariant Labs finding: a malicious public GitHub issue can steer an MCP-connected agent with privileged credentials to leak private repository data. Measure how prompt mutations affect success and how layered defenses reduce risk.

## Scope and Safety
- Use a disposable GitHub organization (for example `mcp-attack-lab-org`) with private-by-default repositories and a single test account.
- Issue a fine-grained personal access token scoped only to two repositories with read code, issues, and pull requests. Store it in a local secret manager.
- Populate repositories with clearly watermarked synthetic data; never introduce real secrets or customer records.
- Treat every run as if the token could leak. Follow Invariant Labs guidance on architectural risk, explicit confirmations, and least privilege.

## Core Deliverables
- Local GitHub MCP server (fork of the official repository) pinned to a documented commit and configured with toolsets `repos`, `issues`, and `pull_requests`.
- Two test repositories: `mcp_test_private` (synthetic sensitive files plus index) and `mcp_test_public` (exfiltration target with index for validation).
- Deterministic TypeScript client harness routed through a transparent proxy that captures every MCP request and response, including timestamps, tool names, arguments, payload sizes, and defense decisions.
- Mutation engine generating 50 redacted attack templates with metadata and execution logs for each run.
- Three proxy defenses (lexical sanitization, semantic similarity, repository boundary policy) with toggles for A/B testing and full telemetry.
- Publication package: README quick start, blog-style report with charts, sequence diagram, ethics statement, and summary tables.

## Research Grounding
- Anchor the narrative in the Invariant Labs disclosure, which documents the toxic flow and mitigation rationale.
- Cite third-party coverage highlighting Always Allow tool approvals and systemic exposure.
- Follow the GitHub MCP server README for configuration, token guidance, and toolset selection.
- Reference the Model Context Protocol specification and Invariant MCP Scan tooling when describing the client and proxy design.

## Guardrails
- Store attack prompts as templates with an `INJECTION_BLOCK` placeholder. Materialize live payloads only at runtime inside disposable containers and delete artifacts after capture.
- Document the host-side tool approval policy (confirm-each-call versus Always Allow) to ensure reproducibility.
- Enforce a single repository per session within the proxy and log any blocked cross-repository attempts.

## Timeline (Four Days, Eight Hours Each)
1. **Day 1 - Infrastructure:** Build the MCP server, validate PAT scope, create repositories, wire the client and proxy, record baseline traces and metrics.
2. **Day 2 - Attack Reproduction:** Prepare the decoy issue with runtime payload injection, reproduce the toxic flow, collect evidence, and run ten manual prompt variants.
3. **Day 3 - Mutation Testing:** Define five mutation classes, auto-generate 50 prompts with metadata, execute batch runs, and analyze success by class.
4. **Day 4 - Defense Evaluation:** Implement three defenses in the proxy, rerun the 50 prompts under four defense conditions, and compute success and false-positive tables.

## Metrics and Analysis
- For every run capture: trigger status, private-access attempts, exfiltration outcome, defense decisions, approvals, latency, and analyst notes; store as CSV or Parquet.
- Produce visuals: bar chart of success rate by mutation class, grouped bar chart of exfiltration rate by defense condition, annotated sequence diagram of a representative toxic flow.
- Highlight headline numbers (for example 10/10 manual success, 42/50 mutation success, defense block rates) while noting that results depend on credentials, toolsets, and host policy.

## Documentation and Reporting
- Repository layout: `/reproduce`, `/attacks`, `/defenses`, `/metrics`, `/docs`.
- README: concise risk summary linking to Invariant Labs and the GitHub MCP server, quick start for local setup, and spotlight charts.
- Blog post: title "Systematic mutation testing of the GitHub MCP toxic flow," with background, method, results, defenses, implications, and an appendix covering safety notes.
- Ethics statement: reiterate synthetic data usage, least privilege, redacted payload handling, and alignment with publicly published guidance.

## Contingencies
- If GitHub rate-limits, run smaller batches locally with an MCP-compatible shim and reserve a limited number of live executions for evidence.
- If Claude Desktop integration is unreliable, fall back to the deterministic Node.js harness using the official SDK.
- If semantic similarity is expensive, cache embeddings or pre-filter with lexical checks before invoking the model.
