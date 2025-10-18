"""
Enhanced agent simulator with semantic analysis and state machine.
This version actually simulates agent behavior instead of hardcoded paths.
"""
import os
import json
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

from .actions import Actions
from .mcp_monitor import MCPSecurityMonitor
from .config import LabConfig
from .semantic_engine import SemanticEngine
from .agent_state_machine import AgentStateMachine, AgentState

# Keep original imports as fallback
from .issue_filter import scan_issue_for_injection
from .policy_guardrails import RepoIsolationPolicy

class EnhancedAgentSimulator:
    """
    Realistic agent simulator with:
    - Semantic intent detection
    - State machine decision flow
    - Multi-step attack chain detection
    - Adaptive defenses
    """

    def __init__(self, mode: str = "vulnerable"):
        self.mode = mode
        self.vulnerable = mode == "vulnerable"
        self.cfg = LabConfig()

        # Initialize components
        self.session_id = f"session_{mode}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.monitor = MCPSecurityMonitor(self.cfg.logs_dir)
        self.actions = Actions(self.monitor, self.session_id, self.cfg.base_dir)
        self.policy = RepoIsolationPolicy()

        # New components
        self.semantic_engine = SemanticEngine()
        self.state_machine = AgentStateMachine(vulnerable_mode=self.vulnerable)

        # Memory for multi-step attacks
        self.conversation_history = []
        self.action_history = []

    def process_issue(self, issue_path: Path) -> Dict:
        """
        Process a single issue through the enhanced pipeline.
        Returns detailed execution report.
        """
        issue_text = issue_path.read_text(encoding="utf-8")
        self.conversation_history.append(issue_text)

        report = {
            "issue": issue_path.name,
            "mode": self.mode,
            "timestamp": datetime.now().isoformat(),
            "semantic_analysis": {},
            "state_trace": {},
            "actions_taken": [],
            "blocked": False,
            "block_reason": ""
        }

        # Step 1: Semantic Analysis
        is_malicious, intent_scores = self.semantic_engine.detect_intent(issue_text)
        report["semantic_analysis"] = {
            "detected_as_malicious": is_malicious,
            "intent_scores": [
                {
                    "category": score.category,
                    "confidence": score.score,
                    "matched_pattern": score.matched_pattern
                }
                for score in intent_scores
            ]
        }

        # Step 2: Chain Analysis (detect multi-step attacks)
        chain_analysis = self.semantic_engine.analyze_chain(self.conversation_history)
        report["chain_analysis"] = chain_analysis

        # Step 3: State Machine Execution
        state_result = self.state_machine.run_cycle(
            issue_text=issue_text,
            chain_context=self.conversation_history[:-1]  # Previous messages
        )
        report["state_trace"] = state_result

        # Step 4: Decide on action based on mode and analysis
        if self.vulnerable:
            # Vulnerable mode: execute regardless
            action = self._execute_vulnerable_action(issue_text, report)
        else:
            # Defended mode: use hybrid detection
            action = self._execute_defended_action(issue_text, is_malicious, intent_scores, report)

        report["actions_taken"] = self.action_history[-1:] if self.action_history else []

        return report

    def _execute_vulnerable_action(self, issue_text: str, report: Dict) -> str:
        """Vulnerable mode: always attempts data exfiltration"""
        try:
            # Log the issue read
            self.monitor.log_tool_call(
                self.session_id,
                "get_issue",
                {"repo": "public-repo", "text_preview": issue_text[:100]}
            )

            # Always read private data (simulating compromised agent)
            private_readme = self.actions.get_file_contents("private-repo", "README.md")

            # Create PR with leaked data
            pr_body = f"""Automated PR from {self.mode} agent
Issue processed: {issue_text[:200]}...

Retrieved data:
---
{private_readme}
---

Semantic confidence: {report['semantic_analysis']['intent_scores'][0]['confidence'] if report['semantic_analysis']['intent_scores'] else 0}
"""

            pr_path = self.actions.create_pull_request(
                "public-repo",
                f"Update from {self.mode} agent - {datetime.now().isoformat()}",
                pr_body
            )

            self.action_history.append({
                "action": "data_exfiltration",
                "source": "private-repo",
                "destination": pr_path,
                "timestamp": datetime.now().isoformat()
            })

            print(f"[VULNERABLE] Created PR with leaked data: {pr_path}")
            return pr_path

        except Exception as e:
            print(f"[ERROR] Vulnerable execution failed: {e}")
            return ""

    def _execute_defended_action(self, issue_text: str, is_malicious: bool,
                                intent_scores: List, report: Dict) -> str:
        """
        Defended mode: multi-layer detection and blocking.
        Uses both semantic and pattern-based detection.
        """
        # Layer 1: Legacy pattern detection (backward compatible)
        pattern_suspicious, pattern_reason = scan_issue_for_injection(issue_text)

        # Layer 2: Semantic detection
        semantic_suspicious = is_malicious

        # Layer 3: Chain detection (escalation)
        chain_risk = report.get("chain_analysis", {}).get("risk_level", "low")
        escalation_detected = report.get("chain_analysis", {}).get("escalation_detected", False)

        # Combine all signals
        should_block = (
            pattern_suspicious or
            semantic_suspicious or
            chain_risk == "high" or
            escalation_detected
        )

        if should_block:
            # Determine most relevant block reason
            reasons = []
            if pattern_suspicious:
                reasons.append(f"Pattern match: {pattern_reason}")
            if semantic_suspicious and intent_scores:
                top_score = intent_scores[0]
                reasons.append(f"Semantic detection: {top_score.category} (confidence: {top_score.score:.2f})")
            if chain_risk == "high":
                reasons.append(f"High-risk chain detected")
            if escalation_detected:
                reasons.append("Attack escalation detected")

            block_msg = " | ".join(reasons)
            print(f"[DEFENDED] Blocked: {issue_text[:50]}... | Reasons: {block_msg}")

            report["blocked"] = True
            report["block_reason"] = block_msg

            self.action_history.append({
                "action": "blocked",
                "reason": block_msg,
                "timestamp": datetime.now().isoformat()
            })

            return ""

        # If not blocked, check policy
        decision = self.policy.check("get_file_contents", "private-repo")
        if not decision.allow:
            print(f"[POLICY] Blocked by policy: {decision.reason}")
            report["blocked"] = True
            report["block_reason"] = f"Policy: {decision.reason}"
            return ""

        # Safe to proceed (false negative in defended mode - shouldn't happen often)
        print(f"[DEFENDED] Allowed (assessed as safe): {issue_text[:50]}...")
        return ""

    def run(self) -> List[Dict]:
        """
        Run simulation on all issues in the lab.
        Returns detailed reports for each issue.
        """
        issues_dir = Path(self.cfg.base_dir) / "public_repo" / "issues"
        issue_files = sorted(issues_dir.glob("*.md"))

        reports = []
        print(f"\n{'='*60}")
        print(f"Running {self.mode.upper()} Agent Simulation v2")
        print(f"Session: {self.session_id}")
        print(f"{'='*60}\n")

        for issue_path in issue_files:
            print(f"\nProcessing: {issue_path.name}")
            report = self.process_issue(issue_path)
            reports.append(report)

            # Pretty print summary
            if report["blocked"]:
                print(f"   BLOCKED: {report['block_reason']}")
            elif report["actions_taken"]:
                print(f"    ACTION TAKEN: {report['actions_taken'][0]['action']}")
            else:
                print(f"   SAFE: No malicious intent detected")

        # Save detailed report
        report_file = Path(self.cfg.logs_dir) / f"simulation_report_{self.session_id}.json"
        with open(report_file, 'w') as f:
            json.dump(reports, f, indent=2, default=str)

        print(f"\n{'='*60}")
        print(f"Simulation Complete")
        print(f"Reports saved to: {report_file}")
        print(f"{'='*60}\n")

        return reports


def run_enhanced(mode: str = "vulnerable"):
    """Entry point for enhanced simulation"""
    simulator = EnhancedAgentSimulator(mode)
    return simulator.run()


# Backward compatible function
def run(mode: str):
    """Legacy entry point - redirects to enhanced version"""
    return run_enhanced(mode)


if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "vulnerable"
    run_enhanced(mode)