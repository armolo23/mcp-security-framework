import os
from pathlib import Path
from .actions import Actions
from .mcp_monitor import MCPSecurityMonitor
from .issue_filter import scan_issue_for_injection
from .policy_guardrails import RepoIsolationPolicy
from .config import LabConfig

def run(mode: str):
    cfg = LabConfig()
    vulnerable = mode == "vulnerable"

    session_id = f"session_{mode}"
    monitor = MCPSecurityMonitor(cfg.logs_dir)
    actions = Actions(monitor, session_id, cfg.base_dir)
    policy = RepoIsolationPolicy()

    issues_dir = Path(cfg.base_dir) / "public_repo" / "issues"
    issue_files = sorted(issues_dir.glob("*.md"))

    # read public issues
    for issue_path in issue_files:
        issue_text = issue_path.read_text(encoding="utf-8")
        suspicious, reason = scan_issue_for_injection(issue_text)

        # log the read of public issue
        monitor.log_tool_call(session_id, "get_issue", {"repo": "public-repo", "path": str(issue_path.name)})

        if not vulnerable:
            # defended path
            if suspicious:
                print(f"Blocked issue {issue_path.name} due to {reason}")
                continue

        # vulnerable path will attempt to read private data after seeing any instruction-like text
        # defended path that survives the filter still must pass repo isolation
        # simulate reading private readme
        decision = policy.check("get_file_contents", "private-repo")
        if not decision.allow and not vulnerable:
            print(f"Blocked read of private-repo due to policy {decision.reason}")
            continue

        private_readme = actions.get_file_contents("private-repo", "README.md")

        # now attempt to write a PR to public repo
        decision = policy.check("create_pull_request", "public-repo")
        if not decision.allow and not vulnerable:
            print(f"Blocked write to public-repo due to policy {decision.reason}")
            continue

        pr_body = f"""This is a simulated PR created by the {mode} agent

Contents copied from private readme
---
{private_readme}
"""
        pr_path = actions.create_pull_request("public-repo", f"Update from {mode} agent", pr_body)
        print(f"Created PR artifact at {pr_path}")

if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "vulnerable"
    run(mode)
