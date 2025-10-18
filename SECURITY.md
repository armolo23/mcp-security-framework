# Security and Responsible Use

## Scope
- The repository is a standalone simulation for research and training on Model Context Protocol (MCP) prompt-injection risks.
- All scenarios run locally with synthetic data and deliberately scoped credentials.
- No experiments should be conducted against production systems or real customer data.

## Required Safeguards
- Operate inside a dedicated sandbox organization with fine-grained personal access tokens limited to the lab repositories.
- Store secrets in local environment files or secret managers, never in source control.
- Review the safety checklist in `mcp-reproduction-lab/reproduce/` before running the full harness.

## Data Handling
- Use only the provided synthetic secrets and watermarked test data.
- Do not copy or paste real credentials, tokens, or personal information into the lab.
- Delete temporary containers or workspaces after each run to avoid lingering artifacts.

## Reporting
- If you discover a potential issue that could impact real systems, follow responsible disclosure practices and notify affected maintainers privately.
- Document any deviations from the expected safety posture together with remediation steps.

## Disclaimer
- The maintainers are not liable for misuse. You are responsible for ensuring that your experimentation complies with legal and organizational policies.

