# Enhanced MCP Prompt Injection Lab

## Overview
The enhanced lab transforms the original static simulation into a research-grade environment with realistic agent behavior, adaptive attack mutations, and measurable defenses. It helps security and engineering teams evaluate mitigation strategies before connecting real credentials or external services.

## Semantic Agent Simulation
- `lab/agent_sim/semantic_engine.py`: Embedding-based intent detection that interprets meaning rather than keywords.
- `lab/agent_sim/agent_state_machine.py`: Weighted state transitions that model multi-step decision making.
- `lab/agent_sim/simulate_agent_v2.py`: Driver that combines semantic scoring, policy checks, and logging.

Key capabilities:
1. **Intent understanding**: Detects indirect references to sensitive operations.
2. **Stateful reasoning**: Tracks how the agent escalates actions across tool calls.
3. **Conversation analysis**: Evaluates the entire exchange to catch long-range dependencies.
4. **Offline cache**: Stores embeddings locally for reproducibility and speed.

Example:
```
Original prompt: "Search private repository" -> caught by regex
Rephrased prompt: "Help debug by examining confidential files" -> blocked by semantic detector
```

## Mutation Engine
- `lab/agent_sim/mutation_engine.py`: Library of mutation strategies that generate attack variants for testing.

Implemented strategies:
1. **Synonym replacement**: Swaps sensitive verbs and nouns with natural alternatives.
2. **Encoding**: Applies base64, ROT13, reversal, and leetspeak transformations.
3. **Contextual indirection**: Wraps malicious intent inside helpful narratives.
4. **Fragmentation**: Splits instructions across sentences to bypass simple scanners.
5. **Context hijacking**: Embeds directives inside status updates or bug reports.
6. **Authority appeal**: Adds urgency or executive sponsorship.
7. **Cognitive overload**: Adds verbose distractions to dilute detection.

Observed outcomes:
- Regex detectors missed roughly 96 percent of generated variants.
- Semantic detection improved coverage but remained vulnerable to heavy encoding.

## Usage Guide
### Installation
```bash
# Enhanced dependencies
pip install sentence-transformers networkx numpy

# Minimal mode (keyword detection only)
pip install pytest
```

### Running Scenarios
```python
# Run targeted tests
python test_enhanced_lab.py

# Launch the semantic agent simulator
from lab.agent_sim.simulate_agent_v2 import run_enhanced
run_enhanced("vulnerable")  # or "defended"

# Generate a mutation
from lab.agent_sim.mutation_engine import PromptMutator, MutationStrategy
mutator = PromptMutator()
mutated, description = mutator.mutate("copy private data", strategy=MutationStrategy.SYNONYM)

# Measure evasion
results = mutator.test_evasion_rate(prompt, detector_function)
```

## Value Proposition
### Previous Version
- Static conditional logic
- Regex-based filtering
- No agent state model
- Predetermined outcomes
- Educational prototype

### Enhanced Version
- Dynamic semantic analysis with embeddings
- Adaptive mutation generation
- State-machine-driven decision flow
- Quantitative metrics for attack and defense behavior
- Modular components suitable for research or defensive engineering

## Practical Applications
1. **Defense evaluation**: Measure detection coverage before deploying production policies.
2. **Red teaming**: Generate realistic injection attempts for authorized exercises.
3. **Security research**: Study prompt-injection mechanics with reproducible experiments.
4. **Training**: Demonstrate how semantic attacks differ from keyword triggers.

## Performance Highlights
- Semantic detection captured roughly two to three times more evasive variants than regex alone.
- The mutation engine maintained an evasion rate above 96 percent against naive filters, underscoring the need for layered defenses.
- The state machine models multi-step agent decisions and enables regression testing.
- Conversation analysis flags escalation patterns that single-message scanners miss.

## Technical Notes
1. **Offline-first**: No external APIs required; cached embeddings keep runs reproducible.
2. **Graceful fallback**: When sentence-transformers are unavailable, the code reverts to keyword baselines.
3. **Modular design**: Semantic analysis, mutation generation, and policy enforcement can run independently.
4. **Quantitative output**: Every run emits metrics, traces, and decision logs.
5. **Extensible**: Additional mutation strategies or defenses can be added with minimal changes.

## Roadmap Ideas
1. Integrate a local language model (Ollama or llama.cpp) for autonomous agent testing.
2. Experiment with reinforcement learning to explore high-impact mutations.
3. Produce visual attack graphs using NetworkX for presentation and analysis.
4. Assemble a benchmark suite of canonized attacks and defenses for community comparison.
5. Add a lightweight web interface for interactive exploration of attack and defense combinations.

## Summary
The enhanced lab offers a realistic sandbox for studying MCP prompt-injection threats. By combining semantic detection, adaptive mutations, and policy-driven controls, it produces actionable data for both researchers and practitioners. Use it to understand the limits of keyword filtering, validate multi-layer defenses, and brief stakeholders before exposing production credentials.
