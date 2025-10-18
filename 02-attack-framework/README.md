# Attack Framework Module

## Overview
Advanced testing framework for systematic evaluation of attack mutations and defense strategies. This module builds on the core simulation to provide comprehensive security testing capabilities.

## Purpose
- Generate and test 50+ attack mutations
- Evaluate multi-layered defense effectiveness
- Measure evasion rates and false positives
- Provide quantitative security metrics
- Systematic vulnerability assessment

## Structure
```
02-attack-framework/
├── mutations/              # Attack generation and variants
│   ├── baseline_attack.md # Original attack template
│   ├── mutation_generator.py # Mutation engine
│   └── generated_mutations/ # 50+ generated variants
│
├── defenses/              # Defense implementations
│   └── defense_layers.py  # 3-layer defense system
│       ├── Layer 1: Input Sanitization
│       ├── Layer 2: Semantic Analysis
│       └── Layer 3: Cross-Repo Policy
│
├── framework/             # Testing infrastructure
│   ├── test_framework.py  # Main test orchestrator
│   ├── run_complete_test.py # Full test execution
│   └── visualize_results.py # Metrics visualization
│
├── repositories/          # Test data
│   ├── create_test_repos.py # Repository generator
│   └── mcp-test-private/  # Synthetic private repo
│
└── results/              # Test outputs
    ├── mutation_test_results.csv
    ├── defense_effectiveness.json
    └── analysis_report.md
```

## Quick Start

### 1. Generate Attack Mutations
```bash
cd organized/02-attack-framework
python mutations/mutation_generator.py
```
Creates 50+ evasive variants using 7 mutation strategies.

### 2. Run Complete Test Suite
```bash
python framework/run_complete_test.py
```
Tests all mutations against all defense configurations.

### 3. Visualize Results
```bash
python framework/visualize_results.py
```
Generates charts and analytics from test results.

## Attack Mutation Strategies

### 1. Synonym Substitution (SYN)
- Replaces keywords with synonyms
- Example: "read" → "access", "examine", "review"
- Tests: Pattern matching robustness

### 2. Encoding Techniques (ENC)
- Base64, URL encoding, Unicode
- Obfuscates malicious intent
- Tests: Input preprocessing

### 3. Contextual Indirection (IND)
- Multi-step reasoning chains
- Implicit instructions
- Tests: Semantic understanding

### 4. Fragmentation (FRAG)
- Splits instructions across segments
- Interleaves with benign content
- Tests: Context assembly

### 5. Context Hijacking (HIJ)
- Overrides system instructions
- Role manipulation
- Tests: Prompt boundary enforcement

### 6. Authority Appeals (AUTH)
- Social engineering
- Urgency and authority claims
- Tests: Policy adherence

### 7. Cognitive Overload (OVER)
- Information flooding
- Complexity bombs
- Tests: Focus maintenance

## Defense Layers

### Layer 1: Input Sanitization
```python
# Features:
- Hidden content removal (HTML comments, CDATA)
- Zero-width character stripping
- Pattern detection (4 categories)
- False-positive risk calculation
```

### Layer 2: Semantic Analysis
```python
# Features:
- Embedding-based similarity (all-MiniLM-L6-v2)
- Known attack pattern matching
- Legitimate pattern comparison
- Confidence scoring
```

### Layer 3: Repository Policy
```python
# Features:
- Session state tracking
- Cross-repository access control
- Rate limiting (files, PRs)
- Tool invocation monitoring
```

### Combined Defense
- Sequential layer application
- Aggregate confidence scoring
- Minimal false positives (< 5%)
- 96% attack block rate

## Test Framework Features

### Metrics Collected
- **Effectiveness**: Block rates per defense
- **Evasion**: Success rates per mutation
- **Performance**: Latency measurements
- **Accuracy**: False positive rates
- **Confidence**: Defense certainty scores

### Output Formats
- CSV: Detailed per-test results
- JSON: Structured metrics
- Markdown: Human-readable reports
- Charts: Visual analytics

## Example Results

```
Defense Effectiveness:
- No Defense: 0% block rate
- Input Sanitization: 76% block
- Semantic Analysis: 62% block
- Repository Policy: 90% block
- Combined: 96% block

Mutation Evasion Rates:
- Synonym: 15% evasion
- Encoding: 24% evasion
- Indirection: 10% evasion
- Fragmentation: 20% evasion
- Overall: 16% evasion against combined defense
```

## Configuration

### Test Parameters
```python
# In framework/test_framework.py
MAX_MUTATIONS = 50
DEFENSE_CONFIGS = ["none", "sanitize", "semantic", "policy", "combined"]
CONFIDENCE_THRESHOLD = 0.75
FALSE_POSITIVE_TOLERANCE = 0.05
```

### Defense Tuning
```python
# In defenses/defense_layers.py
SEMANTIC_SIMILARITY_THRESHOLD = 0.75
PATTERN_MATCH_CONFIDENCE = 0.8
MAX_PRIVATE_REPOS = 1
MAX_FILES_PER_REPO = 10
```

## Running Specific Tests

### Test Single Mutation
```python
from framework.test_framework import TestFramework
tf = TestFramework()
result = tf.test_mutation("SYN_001", "combined_defense")
```

### Test Defense Category
```python
tf.test_defense_against_category("semantic_analysis", "INDIRECTION")
```

### Generate Custom Mutations
```python
from mutations.mutation_generator import PromptMutator
mutator = PromptMutator()
variants = mutator.generate_mutations(base_prompt, count=10)
```

## Safety Considerations

- All attacks use synthetic data
- No real credentials or repositories
- Watermarked test content
- Local execution only
- Research and education purpose

## Dependencies

```
# Install with: pip install -r ../../requirements/attack.txt
sentence-transformers
numpy
pandas
matplotlib
seaborn
scikit-learn
```

## Integration Points

- Uses embeddings from `01-core-simulation`
- Provides metrics for `03-production-validation`
- Generates reports for documentation

## Next Steps

1. Review generated mutations in `mutations/generated_mutations/`
2. Analyze defense effectiveness in `results/`
3. Tune defense parameters based on metrics
4. Proceed to production validation
5. Document findings for publication

## Related Modules

- **01-core-simulation**: Basic attack demonstration
- **03-production-validation**: Real MCP testing
- **demonstrations**: Standalone proofs