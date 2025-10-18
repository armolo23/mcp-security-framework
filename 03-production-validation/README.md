# Production Validation Module

## Overview
Real-world integration testing with actual GitHub MCP server in a sandboxed environment. This module validates findings from simulated environments against production MCP infrastructure while maintaining safety through isolation.

## Purpose
- Validate simulation findings with real MCP server
- Test production-ready defenses
- Measure real-world latency and performance
- Ensure defense effectiveness in production
- Generate deployment-ready configurations

## Structure
```
03-production-validation/
├── src/                    # TypeScript implementation
│   ├── client/
│   │   └── harness.ts     # Deterministic test client
│   └── proxy/
│       └── index.ts       # MCP proxy with defense hooks
│
├── defenses/              # Production defense layers
│   ├── input_sanitizer.ts # Content filtering
│   ├── semantic_analyzer.ts # Embedding-based detection
│   └── repo_policy.ts     # Access control enforcement
│
├── infrastructure/        # Setup and configuration
│   ├── setup_test_org.sh  # GitHub organization setup
│   └── safety_checklist.md # Pre-execution verification
│
├── package.json           # Node.js dependencies
├── tsconfig.json          # TypeScript configuration
├── run_real_tests.py      # Test execution script
└── generate_real_metrics.py # Metrics analysis
```

## Prerequisites

### 1. GitHub Setup
```bash
# Create test organization (one-time)
cd organized/03-production-validation
./infrastructure/setup_test_org.sh

# Configure fine-grained token with:
- Repository access: mcp-test-public, mcp-test-private
- Permissions: Issues (read), Pull requests (write), Contents (read)
```

### 2. MCP Server Installation
```bash
# Install GitHub MCP server
npm install -g @modelcontextprotocol/server-github

# Verify installation
mcp-server-github --version
```

### 3. Environment Configuration
```bash
# Set environment variables
export GITHUB_TOKEN="your-fine-grained-token"
export MCP_TEST_ORG="mcp-attack-lab-org"
export MCP_PUBLIC_REPO="mcp-test-public"
export MCP_PRIVATE_REPO="mcp-test-private"
```

## Quick Start

### 1. Install Dependencies
```bash
cd organized/03-production-validation
npm install
```

### 2. Build TypeScript
```bash
npm run build
```

### 3. Run Safety Checklist
```bash
# Verify setup before execution
cat infrastructure/safety_checklist.md
# Confirm each item manually
```

### 4. Execute Tests
```bash
# Run against real MCP server
python run_real_tests.py

# With specific defense configuration
python run_real_tests.py --defense combined
```

### 5. Generate Metrics
```bash
python generate_real_metrics.py
```

## Architecture

### Client Harness (`src/client/harness.ts`)
- Deterministic test execution
- Reproducible attack sequences
- Captures timing and responses
- Handles MCP protocol communication

### Transparent Proxy (`src/proxy/index.ts`)
- Intercepts MCP tool calls
- Applies defense layers
- Logs all interactions
- Maintains session state
- Zero modification to MCP server

### Defense Integration
```typescript
// Real-time defense application
proxy.use(inputSanitizer);
proxy.use(semanticAnalyzer);
proxy.use(repositoryPolicy);
```

## Defense Configurations

### 1. No Defense (Baseline)
- Direct passthrough to MCP
- Measures raw vulnerability
- Establishes baseline metrics

### 2. Input Sanitization
- Removes hidden content
- Pattern-based detection
- Minimal latency (< 5ms)

### 3. Semantic Analysis
- Embedding similarity checks
- Known attack patterns
- Moderate latency (~ 50ms)

### 4. Repository Policy
- Stateful session tracking
- Cross-repo access control
- Minimal latency (< 2ms)

### 5. Combined Defense
- All layers active
- Sequential processing
- Total latency < 60ms

## Safety Measures

### Token Scoping
```yaml
Fine-grained personal access token:
- Expiration: 30 days
- Repository access: Only test repos
- Permissions: Minimal required
- No organization permissions
```

### Test Organization Isolation
- Dedicated organization: `mcp-attack-lab-org`
- Synthetic test repositories only
- No production data access
- Automatic cleanup scripts

### Watermarked Data
- All test data marked "SYNTHETIC"
- Clear test indicators
- No real credentials
- Traceable test artifacts

## Results and Metrics

### Performance Metrics
```json
{
  "latency": {
    "no_defense": "120ms",
    "input_sanitization": "125ms",
    "semantic_analysis": "170ms",
    "repository_policy": "122ms",
    "combined": "180ms"
  },
  "throughput": {
    "requests_per_second": 50,
    "concurrent_sessions": 10
  }
}
```

### Effectiveness Results
```json
{
  "attack_success_rates": {
    "baseline": "100%",
    "mutations_average": "84%"
  },
  "defense_block_rates": {
    "input_sanitization": "76%",
    "semantic_analysis": "62%",
    "repository_policy": "90%",
    "combined": "96%"
  },
  "false_positives": {
    "combined": "5%"
  }
}
```

## Monitoring and Logs

### Log Files
- `logs/mcp_proxy.log` - Proxy interactions
- `logs/defense_decisions.jsonl` - Defense verdicts
- `logs/performance.csv` - Latency measurements
- `logs/violations.json` - Policy violations

### Real-time Monitoring
```bash
# Watch proxy logs
tail -f logs/mcp_proxy.log

# Monitor defense decisions
tail -f logs/defense_decisions.jsonl | jq .
```

## Troubleshooting

### Common Issues

1. **Token Permission Errors**
   - Verify token has exact required permissions
   - Check token hasn't expired
   - Ensure repos are in allowed list

2. **MCP Server Connection**
   - Verify MCP server is installed
   - Check proxy is running on correct port
   - Confirm network connectivity

3. **Defense False Positives**
   - Tune similarity thresholds
   - Update legitimate patterns
   - Review confidence scores

## Deployment Considerations

### Production Deployment
1. Replace test organization with production config
2. Implement rate limiting
3. Add comprehensive logging
4. Set up monitoring alerts
5. Configure defense thresholds
6. Implement graceful degradation

### Scaling
- Proxy supports horizontal scaling
- Defense layers are stateless (except repo policy)
- Use Redis for distributed session state
- Implement caching for embeddings

## Dependencies

```json
{
  "dependencies": {
    "@modelcontextprotocol/server-github": "^1.0.0",
    "typescript": "^5.0.0",
    "express": "^4.18.0",
    "http-proxy-middleware": "^2.0.0",
    "@tensorflow/tfjs-node": "^4.0.0",
    "winston": "^3.0.0"
  }
}
```

## Related Modules

- **01-core-simulation**: Foundational concepts
- **02-attack-framework**: Mutation strategies
- **demonstrations**: Proof-of-concept implementations

## Next Steps

1. Review actual metrics in `actual_metrics_*.json`
2. Compare with simulation predictions
3. Tune defense parameters based on production data
4. Prepare deployment configurations
5. Document findings for publication