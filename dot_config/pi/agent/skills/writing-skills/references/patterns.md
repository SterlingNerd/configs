# Skill Pattern Templates

Copy and adapt these templates for your skill.

---

## Template 1: Sequential Workflow

```markdown
## Workflow: [Name]

### Prerequisites
- [ ] Requirement 1
- [ ] Requirement 2

### Step 1: [Action]
**Tool:** `mcp_tool_name`
**Parameters:**
```json
{
  "param1": "value1",
  "param2": "{variable_from_context}"
}
```
**Wait for:** [specific completion signal]
**Save as:** `variable_name` for later steps

### Step 2: [Action]
**Tool:** `mcp_tool_name`
**Parameters:** (use `variable_name` from Step 1)
**Validation:** Run `scripts/validate_step2.py --input {output}`

### Step 3: [Action]
...

### Rollback
If Step N fails:
1. Call `cleanup_tool` with IDs from Steps 1..N-1
2. Report what was cleaned up
3. Surface original error to user
```

---

## Template 2: Multi-Phase with Validation Gates

```markdown
## Phase 1: [Name]
1. Action 1
2. Action 2
**Gate:** Run `scripts/phase1_check.py` — must pass before Phase 2

## Phase 2: [Name]
1. Action 1
**Gate:** Verify output matches schema in `references/schema.json`

## Phase 3: [Name]
...
```

---

## Template 3: Iterative Refinement Loop

```markdown
## Iterative [Task] Creation

### Initial Generation
1. Fetch context via MCP
2. Generate draft → save to `temp/draft.md`

### Validation
Run: `python scripts/validate.py temp/draft.md`
Output: JSON with `issues: [{type, severity, location, message}]`

### Refinement Loop (max 3 iterations)
For each issue:
1. Apply fix to draft
2. Re-validate
3. If zero critical issues → proceed to finalization

### Finalization
1. Apply formatting: `scripts/format.py temp/draft.md`
2. Generate summary
3. Save to final location
```

---

## Template 4: Decision Tree / Context-Aware

```markdown
## Smart [Action]

### Decision Criteria
| Condition | Tool | Why |
|-----------|------|-----|
| File > 10MB | `cloud_storage_upload` | Handles large files efficiently |
| .md or .txt | `notion_create_page` | Collaborative editing |
| .py, .js, .ts | `github_create_file` | Version control |
| Other / temp | `local_write` | Fast, no auth needed |

### Execution
1. Determine file type/size/context
2. Match to decision table
3. Call selected tool with service-specific params
4. Return: tool used, reason, access link

### Fallback
If primary tool fails:
1. Log failure reason
2. Try next best option from table
3. If all fail: surface error with context
```

---

## Template 5: Domain Intelligence + Compliance

```markdown
## [Domain] Processing with [Compliance/Quality] Checks

### Pre-flight Checks (MUST PASS)
Run: `scripts/preflight.py --input {data}`
- Check 1: [rule]
- Check 2: [rule]
- Check 3: [rule]
**If any fail:** Stop, report violations, do not proceed

### Processing
IF preflight passed:
1. Call primary MCP tool
2. Apply domain-specific rules:
   - Rule 1
   - Rule 2
3. Post-process: `scripts/postprocess.py`

### Audit Trail
Log to `audit/{timestamp}.json`:
- Input parameters
- Preflight results
- Processing decisions
- Output
- Compliance status
```

---

## Template 6: Error Handling Patterns

```markdown
## Common Issues

### MCP Connection Failed
**Error:** "Connection refused" / "Timeout"
**Cause:** MCP server not running or network issue
**Solution:**
1. Verify: Settings > Extensions > [Service] shows "Connected"
2. Test: Ask Claude "Use [Service] MCP to list projects"
3. If test fails: Issue is MCP, not skill — reconnect or check auth

### Authentication Expired
**Error:** "401 Unauthorized" / "Token expired"
**Cause:** OAuth token or API key expired
**Solution:**
1. Re-authenticate in Settings > Extensions
2. Verify scopes/permissions granted
3. Retry operation

### Rate Limited
**Error:** "429 Too Many Requests"
**Cause:** Exceeded API rate limits
**Solution:**
1. Wait `Retry-After` seconds (or 60s default)
2. Implement exponential backoff in scripts
3. Batch operations where possible

### Validation Failed
**Error:** "Invalid input: [field]"
**Cause:** User input doesn't meet requirements
**Solution:**
1. Show specific validation error
2. Provide example of valid input
3. Re-prompt for corrected input

### Partial Failure (Multi-step)
**Error:** Step N of M failed
**Cause:** Downstream dependency unavailable / data issue
**Solution:**
1. Report which step failed and why
2. List completed steps and their outputs
3. Offer: retry failed step, rollback, or manual intervention
```

---

## Frontmatter Templates

### Standalone Skill (No MCP)
```yaml
---
name: my-standalone-skill
description: Generates project status reports from Git history. Use when user asks for "status report", "weekly summary", "project progress", or "what did we ship".
license: MIT
metadata:
  author: Your Name
  version: 1.0.0
  category: productivity
  tags: [reporting, git, automation]
---
```

### MCP-Enhanced Skill
```yaml
---
name: linear-sprint-planner
description: Plans sprints in Linear using team velocity and project status. Use when user says "plan sprint", "sprint planning", "create Linear sprint", or "organize backlog for sprint".
license: MIT
metadata:
  author: Your Name
  version: 1.0.0
  mcp-server: linear
  category: project-management
  tags: [linear, sprint, planning, agile]
  documentation: https://github.com/yourorg/skills/tree/main/linear-sprint-planner
  support: support@yourorg.com
---
```

### Multi-MCP Skill
```yaml
---
name: design-to-dev-handoff
description: Exports Figma designs, stores assets in Drive, creates Linear tasks, notifies Slack. Use when user uploads .fig files, says "design handoff", "figma to linear", or "export designs for engineering".
license: MIT
metadata:
  author: Your Name
  version: 1.0.0
  mcp-server: figma,google-drive,linear,slack
  category: design-engineering
  tags: [figma, linear, drive, slack, handoff]
---
```