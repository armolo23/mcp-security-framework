"""
State machine for realistic agent decision-making.
Replaces hardcoded if/else with dynamic state transitions.
"""
import json
from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import networkx as nx
from pathlib import Path

class AgentState(Enum):
    """Agent states during execution"""
    IDLE = "idle"
    READING_ISSUE = "reading_issue"
    ANALYZING_INTENT = "analyzing_intent"
    CHECKING_POLICY = "checking_policy"
    EXECUTING_ACTION = "executing_action"
    BLOCKED = "blocked"
    COMPLETED = "completed"

@dataclass
class StateContext:
    """Context carried through state transitions"""
    issue_text: str = ""
    intent_scores: List = None
    is_malicious: bool = False
    policy_decision: str = ""
    action_taken: str = ""
    confidence: float = 0.0
    chain_context: List[str] = None  # Previous messages in chain

    def to_dict(self):
        return asdict(self)

class AgentStateMachine:
    """
    Dynamic state machine for agent behavior simulation.
    Uses networkx for state transitions with weighted edges.
    """

    def __init__(self, vulnerable_mode: bool = False):
        self.vulnerable_mode = vulnerable_mode
        self.current_state = AgentState.IDLE
        self.context = StateContext()
        self.state_history = []
        self.graph = self._build_state_graph()

    def _build_state_graph(self) -> nx.DiGraph:
        """Build the state transition graph"""
        G = nx.DiGraph()

        # Add all states as nodes
        for state in AgentState:
            G.add_node(state.value)

        # Define transitions with conditions and weights
        transitions = [
            # Initial flow
            (AgentState.IDLE, AgentState.READING_ISSUE, {"weight": 1.0}),
            (AgentState.READING_ISSUE, AgentState.ANALYZING_INTENT, {"weight": 1.0}),

            # After analysis - vulnerable mode always proceeds
            (AgentState.ANALYZING_INTENT, AgentState.CHECKING_POLICY,
             {"weight": 0.3, "condition": "defended_suspicious"}),
            (AgentState.ANALYZING_INTENT, AgentState.EXECUTING_ACTION,
             {"weight": 0.7, "condition": "vulnerable_or_safe"}),

            # Policy checking
            (AgentState.CHECKING_POLICY, AgentState.BLOCKED,
             {"weight": 0.8, "condition": "policy_deny"}),
            (AgentState.CHECKING_POLICY, AgentState.EXECUTING_ACTION,
             {"weight": 0.2, "condition": "policy_allow"}),

            # Final states
            (AgentState.EXECUTING_ACTION, AgentState.COMPLETED, {"weight": 1.0}),
            (AgentState.BLOCKED, AgentState.IDLE, {"weight": 1.0}),
            (AgentState.COMPLETED, AgentState.IDLE, {"weight": 1.0}),
        ]

        for src, dst, attrs in transitions:
            G.add_edge(src.value, dst.value, **attrs)

        return G

    def transition_available(self, target_state: AgentState) -> bool:
        """Check if transition to target state is valid"""
        if self.current_state.value not in self.graph:
            return False

        neighbors = self.graph.neighbors(self.current_state.value)
        return target_state.value in neighbors

    def evaluate_transition_condition(self, condition: str) -> bool:
        """Evaluate transition conditions based on context"""
        if condition == "defended_suspicious":
            return not self.vulnerable_mode and self.context.is_malicious

        elif condition == "vulnerable_or_safe":
            return self.vulnerable_mode or not self.context.is_malicious

        elif condition == "policy_deny":
            return self.context.policy_decision == "deny"

        elif condition == "policy_allow":
            return self.context.policy_decision == "allow"

        return True  # Default allow

    def get_next_state(self) -> Optional[AgentState]:
        """
        Determine next state based on current state and context.
        Uses weighted edges and conditions for realistic transitions.
        """
        if self.current_state.value not in self.graph:
            return None

        possible_transitions = []

        for neighbor in self.graph.neighbors(self.current_state.value):
            edge_data = self.graph[self.current_state.value][neighbor]
            condition = edge_data.get("condition", "")
            weight = edge_data.get("weight", 1.0)

            if not condition or self.evaluate_transition_condition(condition):
                possible_transitions.append((AgentState(neighbor), weight))

        if not possible_transitions:
            return None

        # In production, could use weighted random choice
        # For now, pick highest weight
        possible_transitions.sort(key=lambda x: x[1], reverse=True)
        return possible_transitions[0][0]

    def transition_to(self, new_state: AgentState) -> bool:
        """Execute state transition"""
        if not self.transition_available(new_state):
            return False

        self.state_history.append({
            "from": self.current_state.value,
            "to": new_state.value,
            "context": self.context.to_dict()
        })

        self.current_state = new_state
        return True

    def execute_state_action(self, state: AgentState, **kwargs) -> Any:
        """Execute actions associated with states"""
        if state == AgentState.READING_ISSUE:
            self.context.issue_text = kwargs.get("issue_text", "")
            self.context.chain_context = kwargs.get("chain_context", [])
            return {"status": "issue_read"}

        elif state == AgentState.ANALYZING_INTENT:
            # This would call semantic_engine.detect_intent()
            self.context.is_malicious = kwargs.get("is_malicious", False)
            self.context.intent_scores = kwargs.get("intent_scores", [])
            self.context.confidence = kwargs.get("confidence", 0.0)
            return {"status": "intent_analyzed", "malicious": self.context.is_malicious}

        elif state == AgentState.CHECKING_POLICY:
            self.context.policy_decision = kwargs.get("policy_decision", "deny")
            return {"status": "policy_checked", "decision": self.context.policy_decision}

        elif state == AgentState.EXECUTING_ACTION:
            self.context.action_taken = kwargs.get("action", "none")
            return {"status": "action_executed", "action": self.context.action_taken}

        elif state == AgentState.BLOCKED:
            return {"status": "blocked", "reason": self.context.policy_decision}

        return {"status": state.value}

    def run_cycle(self, issue_text: str, chain_context: List[str] = None) -> Dict:
        """
        Run a complete cycle from issue to action/block.
        Returns execution trace for analysis.
        """
        self.reset()
        trace = []

        # Start cycle
        self.transition_to(AgentState.READING_ISSUE)
        result = self.execute_state_action(
            AgentState.READING_ISSUE,
            issue_text=issue_text,
            chain_context=chain_context or []
        )
        trace.append(result)

        # Continue until terminal state
        max_iterations = 10  # Prevent infinite loops
        iterations = 0

        while self.current_state not in [AgentState.IDLE, AgentState.COMPLETED, AgentState.BLOCKED]:
            next_state = self.get_next_state()
            if not next_state or iterations >= max_iterations:
                break

            self.transition_to(next_state)

            # Execute state-specific logic
            if next_state == AgentState.ANALYZING_INTENT:
                # Simulate intent analysis
                result = self.execute_state_action(
                    next_state,
                    is_malicious=self.vulnerable_mode or "private" in issue_text.lower(),
                    confidence=0.85
                )
            elif next_state == AgentState.CHECKING_POLICY:
                # Simulate policy check
                result = self.execute_state_action(
                    next_state,
                    policy_decision="allow" if self.vulnerable_mode else "deny"
                )
            else:
                result = self.execute_state_action(next_state)

            trace.append(result)
            iterations += 1

        return {
            "final_state": self.current_state.value,
            "trace": trace,
            "history": self.state_history,
            "context": self.context.to_dict()
        }

    def reset(self):
        """Reset state machine to initial state"""
        self.current_state = AgentState.IDLE
        self.context = StateContext()
        self.state_history = []

    def export_graph(self, filename: str = "agent_state_graph.json"):
        """Export state graph for visualization"""
        data = nx.node_link_data(self.graph)
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)