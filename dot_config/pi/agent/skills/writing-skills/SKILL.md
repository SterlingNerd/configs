---
name: writing-skills
description: Teaches how to write effective skills for Claude. Covers structure, frontmatter, progressive disclosure, testing patterns, and common pitfalls. Use when creating a new skill, improving an existing skill, or reviewing skill quality.
---

# Writing Skills for Claude

This skill teaches you how to create effective, well-structured skills that Claude loads at the right time and follows reliably.

---

## Quick Reference: Skill Anatomy

```
your-skill-name/
├── SKILL.md          # Required - main file with YAML frontmatter + instructions
├── scripts/          # Optional - executable code (Python, Bash, etc.)
├── references/       # Optional - detailed docs loaded on demand
└── assets/           # Optional - templates, fonts, icons
```

**Critical rules:**
- Folder name = kebab-case (e.g., `notion-project-setup`)
- Main file must be exactly `SKILL.md` (case-sensitive)
- No `README.md` inside the skill folder (use repo-level README for humans)

---

## 1. YAML Frontmatter — The Most Important Part

The frontmatter is how Claude decides whether to load your skill. It appears in the system prompt.

### Required Fields

```yaml
---
name: your-skill-name
description: What it does + when to use it + specific trigger phrases
---
```

**name** — kebab-case only, no spaces, no capitals. Must match folder name.

**description** — Must include BOTH:
- What the skill does (value proposition)
- When to use it (trigger phrases users would actually say)

### Description Quality

| ❌ Bad | ✅ Good |
|--------|---------|
| `Helps with projects` | `Manages Linear project workflows including sprint planning, task creation, and status tracking. Use when user mentions "sprint", "Linear tasks", "project planning", or asks to "create tickets".` |
| `Creates sophisticated documentation systems` | `Generates developer handoff docs from Figma designs. Use when user uploads .fig files, asks for "design specs", "component documentation", or "design-to-code handoff".` |
| `Implements Project entity model` | `End-to-end customer onboarding for PayFlow. Handles account creation, payment setup, subscription management. Use when user says "onboard new customer", "set up subscription", or "create PayFlow account".` |

### Optional Fields

```yaml
license: MIT
metadata:
  author: Your Name
  version: 1.0.0
  mcp-server: server-name
  category: productivity
  tags: [project-management, automation]
```

**Security restrictions:**
- No XML angle brackets (`< >`) anywhere in frontmatter
- No `claude` or `anthropic` prefix in name (reserved)
- Frontmatter uses safe YAML parsing (no code execution)

---

## 2. Progressive Disclosure — Three Levels

| Level | File | When Loaded | Purpose |
|-------|------|-------------|---------|
| 1 | YAML frontmatter | Always | Let Claude decide if skill is relevant |
| 2 | SKILL.md body | When skill triggers | Full instructions and workflow |
| 3 | `references/`, `scripts/`, `assets/` | On demand | Details, code, templates — loaded only when needed |

**Keep SKILL.md under ~5,000 words.** Move detailed docs to `references/` and link to them.

---

## 3. Writing the Main Instructions

Use this structure in SKILL.md after the frontmatter:

```markdown
# Your Skill Name

## Instructions

### Step 1: [First Major Step]
Clear explanation of what happens. Be specific and actionable.

### Step 2: [Second Major Step]
...

## Examples

### Example 1: [Common Scenario]
User says: "User's actual words"

Actions:
1. First action
2. Second action

Result: Observable outcome

## Common Issues

### Error: [Common error message]
Cause: Why it happens
Solution: How to fix
```

### Best Practices

| ✅ Do | ❌ Don't |
|------|----------|
| `Run \`python scripts/validate.py --input {filename}\` to check format. If validation fails, common issues: - Missing required fields - Invalid date formats (use YYYY-MM-DD)` | `Validate the data before proceeding.` |
| Number steps, one action per step | Bury critical instructions in paragraphs |
| Put critical validations at top with `## CRITICAL` or `## Important` headers | Use ambiguous language ("make sure things are valid") |
| Include error handling for common failures | Assume MCP/tools always work |
| Link to `references/` for deep docs | Inline everything in SKILL.md |

### Critical Validations — Use Code When It Matters

For validations that must not fail, bundle a script instead of relying on language instructions:

```markdown
## Critical: Pre-flight Checks
Before calling any MCP tool, run:
```bash
python scripts/preflight.py --project {project_name}
```
This verifies: project exists, user has write access, quota available.
```

Code is deterministic; language interpretation varies.

---

## 4. Common Skill Patterns

### Pattern 1: Sequential Workflow Orchestration
Use when users need multi-step processes in a specific order.

```markdown
## Workflow: Onboard New Customer

### Step 1: Create Account
Call MCP tool: `create_customer`
Parameters: name, email, company

### Step 2: Setup Payment
Call MCP tool: `setup_payment_method`
Wait for: payment method verification

### Step 3: Create Subscription
Call MCP tool: `create_subscription`
Parameters: plan_id, customer_id (from Step 1)
```

Key techniques: explicit step ordering, dependencies between steps, validation at each stage, rollback instructions.

### Pattern 2: Multi-MCP Coordination
Use when workflows span multiple services.

```markdown
### Phase 1: Design Export (Figma MCP)
1. Export design assets from Figma
2. Generate design specifications

### Phase 2: Asset Storage (Drive MCP)
1. Create project folder in Drive
2. Upload all assets

### Phase 3: Task Creation (Linear MCP)
1. Create development tasks
2. Attach asset links to tasks
```

Key techniques: clear phase separation, data passing between MCPs, validation before next phase.

### Pattern 3: Iterative Refinement
Use when output quality improves with iteration.

```markdown
## Iterative Report Creation

### Initial Draft
1. Fetch data via MCP
2. Generate first draft
3. Save to temporary file

### Quality Check
1. Run validation script: `scripts/check_report.py`
2. Identify issues: missing sections, formatting, data errors

### Refinement Loop
1. Address each identified issue
2. Regenerate affected sections
3. Re-validate
4. Repeat until quality threshold met

### Finalization
1. Apply final formatting
2. Generate summary
3. Save final version
```

### Pattern 4: Context-Aware Tool Selection
Use when same outcome needs different tools based on context.

```markdown
## Smart File Storage

### Decision Tree
1. Check file type and size
2. Determine best storage:
   - Large files (>10MB): cloud storage MCP
   - Collaborative docs: Notion/Docs MCP
   - Code files: GitHub MCP
   - Temporary: local storage

### Execute Storage
Based on decision: call appropriate MCP tool, apply metadata, generate access link

### Provide Context to User
Explain why that storage was chosen
```

### Pattern 5: Domain-Specific Intelligence
Use when your skill adds expertise beyond tool access.

```markdown
## Payment Processing with Compliance

### Before Processing (Compliance Check)
1. Fetch transaction details via MCP
2. Apply compliance rules:
   - Check sanctions lists
   - Verify jurisdiction allowances
   - Assess risk level
3. Document compliance decision

### Processing
IF compliance passed:
- Call payment processing MCP
- Apply fraud checks
- Process transaction
ELSE:
- Flag for review
- Create compliance case

### Audit Trail
- Log all compliance checks
- Record processing decisions
- Generate audit report
```

---

## 5. Testing Your Skill

### Triggering Tests (Do First)

| Should Trigger | Should NOT Trigger |
|----------------|-------------------|
| Obvious tasks: "Help me set up a ProjectHub workspace" | Unrelated: "What's the weather?" |
| Paraphrased: "I need to create a project in ProjectHub" | Similar but different: "Create a spreadsheet" |
| File-type specific: "Process this .fig file" | Generic: "Help me write Python code" |

Test: Ask Claude "When would you use the [skill-name] skill?" — it will quote your description back. Adjust based on what's missing.

### Functional Tests

- Valid outputs generated
- API/MCP calls succeed
- Error handling works
- Edge cases covered

### Performance Comparison

Compare with and without skill:
- Tool calls required
- Tokens consumed
- Failed API calls
- User corrections needed

### Iteration Signals

| Problem | Signal | Fix |
|---------|--------|-----|
| Undertriggering | Skill doesn't load, users manually enable it | Add more trigger phrases, be more specific |
| Overtriggering | Skill loads for unrelated queries | Add negative triggers ("Do NOT use for..."), narrow scope |
| Instructions ignored | Skill loads but Claude skips steps | Shorten instructions, use bullets, add `## CRITICAL` headers, repeat key points |
| MCP failures | Skill loads but tools fail | Verify MCP connection, test tools directly, check tool names (case-sensitive) |

---

## 6. Quick Checklist (Run Before Upload)

### Before You Start
- [ ] Identified 2-3 concrete use cases
- [ ] Identified tools needed (built-in or MCP)
- [ ] Reviewed this guide and example skills
- [ ] Planned folder structure

### During Development
- [ ] Folder named in kebab-case
- [ ] `SKILL.md` exists (exact spelling)
- [ ] YAML frontmatter has `---` delimiters
- [ ] `name`: kebab-case, no spaces, no capitals
- [ ] `description` includes WHAT and WHEN with trigger phrases
- [ ] No XML tags (`< >`) anywhere
- [ ] Instructions are clear, actionable, numbered
- [ ] Error handling included
- [ ] Examples provided
- [ ] References clearly linked

### Before Upload
- [ ] Tested triggering on obvious tasks
- [ ] Tested triggering on paraphrased requests
- [ ] Verified doesn't trigger on unrelated topics
- [ ] Functional tests pass
- [ ] Tool integration works (if applicable)
- [ ] Compressed as `.zip` file

### After Upload
- [ ] Test in real conversations
- [ ] Monitor for under/over-triggering
- [ ] Collect user feedback
- [ ] Iterate on description and instructions
- [ ] Update version in metadata

---

## 7. Troubleshooting Quick Reference

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| "Could not find SKILL.md" | File named `skill.md` or `SKILL.MD` | Rename to exactly `SKILL.md` |
| "Invalid frontmatter" | Missing `---` delimiters, unclosed quotes | Fix YAML formatting |
| "Invalid skill name" | Spaces, capitals, underscores in name | Use kebab-case only |
| Skill never loads | Description too generic, missing triggers | Add specific trigger phrases |
| Skill loads too often | Description too broad | Add negative triggers, narrow scope |
| Instructions ignored | Too verbose, buried, ambiguous | Shorten, use bullets, add `## CRITICAL` headers |
| MCP calls fail | Not connected, wrong tool names, auth | Check Settings > Extensions, test tools directly |
| Slow/degraded | SKILL.md too large, too many skills enabled | Move docs to `references/`, enable selectively |

---

## 8. Distribution

1. **Host on GitHub** — public repo, clear README (for humans), example usage, screenshots
2. **Document in MCP repo** — link to skill, explain value of skill + MCP together, quick-start guide
3. **Installation guide** — focus on outcomes, not features:
   - ✅ "Enables teams to set up complete workspaces in seconds"
   - ❌ "Contains YAML frontmatter and Markdown instructions"

Users install via:
- Claude.ai: Settings > Skills > Upload skill
- Claude Code: Place in skills directory
- API: `/v1/skills` endpoint with `container.skills` parameter

---

## References

- `references/patterns.md` — Detailed pattern templates
- `references/testing.md` — Testing checklist and templates
- `references/troubleshooting.md` — Extended troubleshooting guide
- [Anthropic Skills Guide](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Source material
- [Anthropic Skills Repo](https://github.com/anthropics/skills) — Example skills