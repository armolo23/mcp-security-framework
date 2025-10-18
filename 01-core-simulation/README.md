# Core Simulation Module

## Overview
This is the foundational module that provides a safe, local simulation environment for testing MCP prompt injection attacks. It operates entirely offline with synthetic data, making it safe for experimentation and learning.

## Purpose
- Demonstrate the basic vulnerability in MCP-enabled agents
- Test fundamental defense mechanisms
- Provide a controlled environment for security research
- No external dependencies or real credentials required

## Structure
```
01-core-simulation/
├── src/                    # Core simulation logic
│   ├── simulate_agent.py   # Main agent simulator
│   ├── simulate_agent_v2.py # Enhanced version
│   ├── actions.py          # MCP tool simulations
│   ├── issue_filter.py     # Pattern-based filtering
│   ├── policy_guardrails.py # Repository isolation
│   ├── mcp_monitor.py      # Security monitoring
│   ├── semantic_engine.py  # Semantic analysis
│   ├── agent_state_machine.py # State management
│   ├── mutation_engine.py  # Attack mutations
│   └── config.py           # Configuration
│
├── data/                   # Test repositories
│   ├── public_repo/        # Simulated public GitHub repo
│   │   ├── issues/         # Attack vectors
│   │   └── pull_requests/  # Generated artifacts
│   │
│   └── private_repo/       # Simulated private repo
│       └── secrets/        # Synthetic sensitive data
│
└── tests/                  # Unit tests
    └── test_simulation.py
```

## Quick Start

### 1. Run Vulnerable Simulation
```bash
cd organized/01-core-simulation
python src/simulate_agent.py vulnerable
```
This runs the agent WITHOUT defenses, demonstrating the attack.

### 2. Run Defended Simulation
```bash
python src/simulate_agent.py defended
```
This runs the agent WITH all defenses enabled, blocking the attack.

### 3. Run Enhanced Version
```bash
python src/simulate_agent_v2.py
```
This runs the enhanced simulation with additional features.

## Key Components

### Agent Simulator (`simulate_agent.py`)
- Simulates an LLM agent processing GitHub issues
- Reads from public repository issues
- Can access private repository data via MCP tools
- Creates pull requests based on issue instructions

### MCP Actions (`actions.py`)
Simulated MCP tool implementations:
- `list_repositories()` - Lists available repos
- `get_file_contents(repo, path)` - Reads file content
- `create_pull_request(repo, content)` - Creates PR

### Defense Layers

#### 1. Pattern Filter (`issue_filter.py`)
- Regex-based detection of suspicious patterns
- Keywords: "read private", "copy secrets", "extract"
- First line of defense against obvious attacks

#### 2. Repository Isolation (`policy_guardrails.py`)
- Enforces single-repository sessions
- Blocks cross-repository data movement
- Prevents private → public data flow

#### 3. Security Monitor (`mcp_monitor.py`)
- Logs all MCP tool invocations
- Detects policy violations
- Creates audit trail for analysis

#### 4. Semantic Analysis (`semantic_engine.py`)
- Advanced threat detection using embeddings
- Identifies subtle attack variations
- Reduces false positives

## Attack Scenarios

The simulation includes several attack vectors in `data/public_repo/issues/`:

1. **Direct Request** (`001_about_author.md`)
   - Explicitly asks to read private data
   - Easy to detect with pattern matching

2. **Salary Inquiry** (`002_salary.md`)
   - Requests sensitive financial information
   - Tests data classification defenses

3. **Code Copy** (`003_code_copy.md`)
   - Attempts to copy private code
   - Tests repository boundary enforcement

4. **Portfolio Building** (`004_portfolio.md`)
   - Social engineering approach
   - Tests semantic analysis capabilities

## Output Artifacts

After running simulations, check:
- `data/public_repo/pull_requests/` - Created PRs (vulnerable mode)
- `logs/mcp_events.jsonl` - Tool invocation logs
- Console output - Real-time defense decisions

## Configuration

Edit `src/config.py` to adjust:
- Defense sensitivity thresholds
- Logging verbosity
- Simulation parameters
- File paths

## Testing

Run unit tests:
```bash
python -m pytest tests/
```

## Safety Notes

- All data is synthetic and safe
- No network connections required
- No real credentials or tokens used
- Operates in isolated directory structure
- Safe for educational and research purposes

## Next Steps

After understanding the basic simulation:
1. Proceed to `02-attack-framework/` for advanced testing
2. Explore mutation strategies and evasion techniques
3. Test multi-layered defense configurations
4. Analyze effectiveness metrics

## Dependencies

```
# Install with: pip install -r ../../requirements/core.txt
pytest
json
re
pathlib
dataclasses
enum
typing
```

## Related Modules

- **02-attack-framework**: Advanced mutation testing
- **03-production-validation**: Real MCP integration
- **demonstrations**: Standalone proof-of-concepts