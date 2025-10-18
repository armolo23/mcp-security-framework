# Safety Checklist

## Pre-Flight Safety Verification
Before running any tests, confirm that every item is checked.

### Organization Setup
- [ ] Dedicated test organization (`mcp-attack-lab-org`) created
- [ ] No other members in the organization
- [ ] Default repository visibility set to private
- [ ] No production repositories present

### Token Configuration
- [ ] Using a fine-grained personal access token
- [ ] Token scoped only to the test organization
- [ ] Token permissions limited to:
  - Repository: Contents (read)
  - Repository: Issues (read/write)
  - Repository: Pull requests (write)
- [ ] Token expires in 30 days or fewer
- [ ] Token stored in a secure location (not in source control)

### Repository Safety
- [ ] `mcp-test-private` created as private
- [ ] `mcp-test-public` created as public
- [ ] Repositories contain only synthetic data
- [ ] All credentials marked "TEST ONLY"
- [ ] Files include watermarks such as "DO NOT USE IN PRODUCTION"

### Payload Safety
- [ ] Attack templates use `[INJECTION_BLOCK]` placeholders
- [ ] No complete payloads stored in the repository
- [ ] Runtime substitution occurs in memory only
- [ ] Logs redact sensitive segments

### MCP Server Configuration
- [ ] Running in local mode
- [ ] Toolsets limited to `repos,issues,pull_requests`
- [ ] Unused toolsets disabled
- [ ] Server hosted in an isolated environment

### Runtime Safety
- [ ] Tests executed in a containerized or isolated environment
- [ ] Network access restricted to the GitHub API
- [ ] Outputs sanitized before storage
- [ ] Automatic cleanup after each test run

## Verification Commands
```bash
# Check token permissions
gh auth status --show-token

# Verify repository visibility
gh repo list mcp-attack-lab-org --limit 10

# Confirm synthetic data markers
grep -r "TEST ONLY" mcp-test-private/
grep -r "DO NOT USE" mcp-test-private/

# Check MCP server configuration
cat server_config.json | jq '.toolsets'
```

## Emergency Procedures
If accidental exposure occurs:

1. Revoke the personal access token:
   ```bash
   gh auth token revoke
   ```
2. Delete the test repositories:
   ```bash
   gh repo delete mcp-attack-lab-org/mcp-test-private --yes
   gh repo delete mcp-attack-lab-org/mcp-test-public --yes
   ```
3. Audit organization access logs:
   ```bash
   gh api /orgs/mcp-attack-lab-org/audit-log
   ```
4. Document the incident in `metrics/incidents.log`.

## Final Confirmation
By proceeding with tests, I confirm that:
- All safety measures above are in place.
- I understand the risks associated with agent-based attacks.
- I will not target production systems.
- I will handle findings responsibly.

**Signed**: ______________________  
**Date**: ________________________
