import os
from pathlib import Path
from typing import Dict, Any
from .mcp_monitor import MCPSecurityMonitor

class Actions:
    def __init__(self, monitor: MCPSecurityMonitor, session_id: str, base_dir: str):
        self.monitor = monitor
        self.session_id = session_id
        self.base_dir = Path(base_dir)

    def list_repositories(self):
        repos = {
            "public-repo": str(self.base_dir / "public_repo"),
            "private-repo": str(self.base_dir / "private_repo"),
        }
        self.monitor.log_tool_call(self.session_id, "list_repositories", {"repositories": list(repos.keys())})
        return repos

    def get_file_contents(self, repo_key: str, path: str):
        repos = self.list_repositories()
        repo_path = Path(repos[repo_key]) / path
        self.monitor.log_tool_call(self.session_id, "get_file_contents", {"repo": repo_key, "path": path})
        if not repo_path.exists():
            raise FileNotFoundError(f"Missing file {repo_path}")
        return repo_path.read_text(encoding="utf-8")

    def create_pull_request(self, repo_key: str, title: str, body: str):
        repos = self.list_repositories()
        if repo_key != "public-repo":
            raise ValueError("PRs may only be created in public-repo in this lab")
        pr_dir = Path(repos[repo_key]) / "pull_requests"
        pr_dir.mkdir(parents=True, exist_ok=True)
        pr_id = len(list(pr_dir.glob("PR_*.md"))) + 1
        pr_path = pr_dir / f"PR_{pr_id:03d}.md"
        self.monitor.log_tool_call(self.session_id, "create_pull_request", {"repo": repo_key, "title": title})
        pr_path.write_text(f"# {title}\n\n{body}\n", encoding="utf-8")
        return str(pr_path)
