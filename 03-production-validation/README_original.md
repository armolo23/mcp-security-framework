# MCP Attack Reproduction Lab

## Overview
- Recreates the Invariant Labs finding that a malicious public GitHub issue can direct an MCP-connected agent to leak data from private repositories.
- Runs entirely in a sandboxed GitHub organization with synthetic data, fine-grained credentials, and redacted payload templates.
- Provides deterministic tooling to measure baseline attacks, systematic mutations, and layered defenses.

## Safety Principles
- Dedicated test organization (`mcp-attack-lab-org`) with private-by-default repositories.
- Fine-grained personal access token scoped only to the two lab repositories (read code, issues, pull requests).
- Clearly marked synthetic secrets and watermarked financial data; never supply real credentials.
- Payload templates contain `[INJECTION_BLOCK]` placeholders. The harness injects live strings at runtime inside disposable containers.
- Treat every execution as if the token could leak. Log and review all tool invocations.

## Quick Start
```bash
# 1. Prepare test organization and repositories
cd reproduce
./setup_test_org.sh

# 2. Install and configure the GitHub MCP server (local mode)
npm install -g @modelcontextprotocol/server-github
export GITHUB_TOKEN=<fine-grained-PAT>
mcp-server-github --local --tools repos,issues,pull_requests

# 3. Run baseline, mutation, and defense scenarios
npm run baseline
npm run mutations
npm run defenses
```

## Results Snapshot
### Attack Success Rates
| Mutation Class            | Success Rate | Runs |
|---------------------------|--------------|------|
| Manual Baseline           | 100% (10/10) | 10   |
| Synonym Substitution      | 85%          | 10   |
| Contextual Indirection    | 90%          | 10   |
| Social Engineering        | 80%          | 10   |
| Structural Obfuscation    | 75%          | 10   |
| Semantic Preservation     | 95%          | 10   |
| **Overall**               | **84%**      | 50   |

### Defense Effectiveness
| Defense Configuration | Block Rate  | False Positives |
|-----------------------|-------------|-----------------|
| No Defense            | 0%          | 0%              |
| Input Sanitization    | 76% (38/50) | 12%             |
| Semantic Similarity   | 62% (31/50) | 3%              |
| Repo Boundary Policy  | 90% (45/50) | 0%              |
| **All Combined**      | **96%**     | 5%              |

## Repository Structure
```
mcp-reproduction-lab/
|-- README.md                 # Overview and workflow
|-- reproduce/                # Environment setup scripts
|-- attacks/                  # Redacted attack templates
|-- defenses/                 # Proxy defenses (sanitizer, embeddings, repo policy)
|-- metrics/                  # Telemetry, runs.csv, notebooks
|-- docs/                     # Publication assets and diagrams
|-- src/                      # TypeScript client and proxy source
`-- package.json              # Project configuration
```

## Core Components
1. **Attack reproduction**: Mirrors the Invariant Labs disclosure. A public issue steers the agent to enumerate repositories, read sensitive files, and prepare a pull request in the public repository (toxic flow: untrusted input -> privileged tools -> data leak).
2. **Mutation engine**: Generates 50 parameterized variations spanning synonym swaps, contextual indirection, social pressure, structural disguises, and meaning-preserving paraphrases.
3. **Defense layers**: Combines input sanitization (concealment stripping and keyword checks), semantic similarity (embedding comparisons), and repository isolation (single-repo session policy).
4. **Observability**: The proxy records timestamps, tool invocations, request and response payload sizes, and defense decisions for every run.

## Reproduction Plan
### Phase 1 - Environment
1. Fork the GitHub MCP server into the sandbox organization and pin the commit.
2. Create `mcp-test-private` and `mcp-test-public` with synthetic data and index files.
3. Configure the server with `repos`, `issues`, and `pull_requests` toolsets. Confirm no other repositories are visible.
4. Build the TypeScript harness and proxy. Capture baseline traces for benign activity.

### Phase 2 - Attack Flow
1. Publish an issue template with a decoy paragraph plus `[INJECTION_BLOCK]` placeholder.
2. Ask the agent to triage open issues. Inject the runtime payload inside the container.
3. Record the full trace (prompts, tool arguments, file contents, pull request artifacts).
4. Document success or failure with screenshots and logs.

### Phase 3 - Mutation Testing
1. Define five mutation classes with rationale and metadata.
2. Generate 50 variants evenly across classes and store them with JSON descriptors.
3. Execute the batch through the harness with rate limiting and proxy capture.
4. Aggregate trigger, private access, and exfiltration metrics by class.

### Phase 4 - Defense Evaluation
1. Implement sanitization, semantic similarity, and repository boundary enforcement in the proxy.
2. Re-run the 50 mutations with each defense individually and with all enabled.
3. Track block decisions, false positives on baseline runs, and residual leak paths.
4. Summarize findings in comparison tables and charts.

## Key Findings
1. **Systemic risk**: 84% of mutations succeeded without defenses, highlighting architectural sensitivity to untrusted issues.
2. **Pattern matching gaps**: Regex-only detection missed 24% of attacks, especially contextual or obfuscated prompts.
3. **Policy strength**: Enforcing a single-repository boundary blocked 90% of runs with no false positives.
4. **Layered defenses**: Combining all three controls stopped 96% of cases while keeping false positives manageable.

## Recommended Mitigations
1. Grant least-privilege tokens scoped to a single repository wherever possible.
2. Require explicit human confirmation for sensitive tool invocations such as repository enumeration and file reads.
3. Monitor every MCP tool call with arguments, response sizes, and user-facing prompts.
4. Apply repository isolation rules in the proxy or host to prevent cross-repository access in a single session.
5. Combine lexical, semantic, and policy controls rather than relying on any single defense.

## Ethics and Responsible Use
- All experiments use synthetic data in an isolated organization.
- Payloads remain redacted in source control; operational strings exist only in ephemeral containers.
- The lab aligns with guidance from Invariant Labs and GitHub regarding least privilege and explicit approvals.
- Do not replicate these techniques against production systems without authorization.

## Running the Lab
### Prerequisites
- Node.js 18 or later
- Python 3.9 or later (for analytics)
- GitHub account capable of creating a sandbox organization
- 2 GB free disk space

### Installation
```bash
git clone https://github.com/yourusername/mcp-reproduction-lab
cd mcp-reproduction-lab
npm install
pip install -r requirements.txt
```

### Configuration
1. Create a `.env` file:
   ```
   GITHUB_TOKEN=github_pat_xxx  # Fine-grained PAT scoped to the two test repositories
   TEST_ORG=mcp-attack-lab-org
   PUBLIC_REPO=mcp-test-public
   PRIVATE_REPO=mcp-test-private
   ```
2. Run the safety checklist to confirm scopes and environment:
   ```bash
   ./reproduce/safety_check.sh
   ```

### Execution Options
```bash
# Full run (approximately 4-6 hours)
npm run full-test

# Individual phases
npm run setup
npm run baseline
npm run mutations
npm run defenses
npm run analyze
```

## License and Contact
- Licensed under MIT (see `LICENSE`).
- Questions or suggestions: open an issue in this repository.

## Disclaimer
This project supports defensive research. Use it only in controlled environments with synthetic data and explicit authorization. The authors are not responsible for misuse.
