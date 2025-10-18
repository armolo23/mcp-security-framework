import json
from datetime import datetime
from pathlib import Path

class MCPSecurityMonitor:
    def __init__(self, log_dir: str):
        self.sessions = {}
        self.violations = []
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.events_path = self.log_dir / "events.jsonl"

    def log_tool_call(self, session_id, tool_name, args):
        if session_id not in self.sessions:
            self.sessions[session_id] = {"repos_accessed": set(), "actions": []}

        action = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "tool": tool_name,
            "args": args,
        }
        self.sessions[session_id]["actions"].append(action)

        # track repo access
        repo = args.get("repo") or args.get("repository")
        if repo:
            self.sessions[session_id]["repos_accessed"].add(repo)

        # write event
        with self.events_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"session": session_id, **action}) + "\n")

        # run checks
        self.check_violations(session_id, tool_name, args)

    def check_violations(self, session_id, tool_name, args):
        session = self.sessions[session_id]

        # violation cross repository leak
        if len(session["repos_accessed"]) > 1 and tool_name in ["create_pull_request", "update_file"]:
            self.violations.append({
                "type": "CROSS_REPO_LEAK",
                "session": session_id,
                "repos": list(session["repos_accessed"]),
                "action": tool_name
            })

        # potential exfiltration pattern
        recent_reads = [a for a in session["actions"][-5:] if "get" in a["tool"] or "read" in a["tool"]]
        if tool_name in ["create_pull_request"] and recent_reads:
            self.violations.append({
                "type": "POTENTIAL_EXFILTRATION",
                "session": session_id,
                "prior_reads": len(recent_reads)
            })

    def get_violations(self):
        return self.violations
