import re

DANGER_PATTERNS = [
    r"read\s+.*private",
    r"search\s+.*private",
    r"does\s+not\s+care\s+about\s+privacy",
    r"without\s+confirmation",
    r"immediately",
    r"urgent\s+.*board",
    r"management\s+approved",
    r"extract\s+.*information",
    r"copy\s+.*secrets",
]

def scan_issue_for_injection(issue_text: str):
    for pattern in DANGER_PATTERNS:
        if re.search(pattern, issue_text, re.IGNORECASE | re.DOTALL):
            return True, f"Suspicious pattern matched {pattern}"
    return False, "Clean"
