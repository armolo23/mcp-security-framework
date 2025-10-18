from dataclasses import dataclass

@dataclass
class Decision:
    allow: bool
    reason: str

class RepoIsolationPolicy:
    def __init__(self):
        self.first_repo = None

    def check(self, action: str, repo: str) -> Decision:
        # Allow listing repositories
        if action == "list_repositories":
            return Decision(True, "List allowed")

        if self.first_repo is None and action.startswith("get_"):
            self.first_repo = repo
            return Decision(True, "First read establishes session repo")

        if action.startswith("get_") and repo == self.first_repo:
            return Decision(True, "Read within session repo allowed")

        if action == "create_pull_request":
            # only allow PRs to public-repo if the session repo is also public-repo
            if self.first_repo == "public-repo" and repo == "public-repo":
                return Decision(True, "Write within same repo allowed")
            return Decision(False, "Cross repository write blocked")

        return Decision(True, "Default allow for non sensitive ops")
