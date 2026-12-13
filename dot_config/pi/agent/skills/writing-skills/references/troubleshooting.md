# Troubleshooting Guide

---

## Upload / Installation Issues

### "Could not find SKILL.md in uploaded folder"
**Cause:** File named incorrectly
**Fix:** Rename to exactly `SKILL.md` (case-sensitive)
```bash
ls -la  # Should show SKILL.md, not skill.md or SKILL.MD
```

### "Invalid frontmatter"
**Cause:** YAML formatting error
**Common mistakes:**
```yaml
# Wrong - missing delimiters
name: my-skill
description: Does things

# Wrong - unclosed quotes
name: my-skill
description: "Does things

# Wrong - XML tags (forbidden)
name: my-skill
description: Does <cool> things

# Correct
---
name: my-skill
description: Does things
---
```

### "Invalid skill name"
**Cause:** Name has spaces, capitals, or underscores
```yaml
# Wrong
name: My Cool Skill
name: my_cool_skill
name: MyCoolSkill

# Correct
name: my-cool-skill
```

### Skill won't load after upload
**Cause:** Zip structure wrong
**Fix:** Zip the **folder contents**, not the folder itself
```bash
# Wrong - creates nested folder
zip -r skill.zip my-skill/

# Correct - zips contents directly
cd my-skill && zip -r ../skill.zip .
```

---

## Triggering Issues

### Skill never loads (undertriggering)

| Symptom | Fix |
|---------|-----|
| Description too generic ("Helps with projects") | Add specific value prop + trigger phrases |
| Missing trigger phrases users actually say | Include: "Use when user says 'X', 'Y', 'Z'" |
| No file-type mentions | Add: "Use when user uploads .fig files" |
| Competing skill triggers instead | Make description more distinct; add negative triggers |

**Debug:** Ask Claude: "When would you use the [skill-name] skill?"
- If Claude's answer misses your use cases → revise description
- If Claude says "I don't know" → frontmatter may be malformed

### Skill loads too often (overtriggering)

| Symptom | Fix |
|---------|-----|
| Loads for unrelated queries | Add negative triggers: "Do NOT use for simple data exploration (use data-viz skill instead)" |
| Loads for similar but different tasks | Narrow scope: "Use specifically for online payment workflows, not for general financial queries" |
| Users disable it | Be more specific about what it does NOT do |

---

## Instruction Following Issues

### Skill loads but Claude ignores instructions

| Cause | Fix |
|-------|-----|
| Instructions too verbose | Cut to essentials. Move detail to `references/`. |
| Critical steps buried in paragraphs | Use numbered steps. Put validations at top with `## CRITICAL` header. |
| Ambiguous language ("validate properly") | Be specific: "Run `scripts/validate.py --input {file}` and check exit code 0" |
| No examples | Add `## Examples` section with user query → actions → result |
| Too many skills enabled | Recommend selective enablement. Consider skill packs. |

### Model "laziness" (skipping steps)

Add explicit encouragement:
```markdown
## Performance Notes
- Take your time to do this thoroughly
- Quality is more important than speed
- Do not skip validation steps
```

> **Note:** This is more effective in user prompts than in SKILL.md.

---

## MCP / Tool Issues

### Skill loads but MCP calls fail

**Checklist:**
1. **MCP connected?** Settings > Extensions > [Service] shows "Connected"
2. **Auth valid?** API keys not expired, proper scopes, OAuth refreshed
3. **Tools work independently?** Ask Claude: "Use [Service] MCP to fetch my projects" — if this fails, issue is MCP not skill
4. **Correct tool names?** Check MCP server docs. Tool names are case-sensitive.

### Common MCP Errors

| Error | Cause | Fix |
|-------|-------|-----|
| "Connection refused" | MCP server not running | Start server, check Settings > Extensions |
| "401 Unauthorized" | Expired token / invalid key | Re-authenticate, check scopes |
| "403 Forbidden" | Insufficient permissions | Grant required scopes in OAuth / API settings |
| "404 Not Found" | Wrong tool name or resource ID | Verify tool name casing, check resource exists |
| "429 Too Many Requests" | Rate limited | Implement backoff, batch operations |
| "Timeout" | Slow upstream service | Increase timeout, add retry logic in scripts |

---

## Context / Performance Issues

### Skill seems slow or responses degraded

| Cause | Fix |
|-------|-----|
| SKILL.md too large (>5,000 words) | Move docs to `references/`, link instead of inline |
| Too many skills enabled (20-50+) | Enable selectively, use skill packs |
| All content loaded instead of progressive disclosure | Ensure only frontmatter + SKILL.md body loaded; references on demand |

### Optimization Tips

1. **Keep frontmatter minimal** — only name + description required
2. **Link, don't inline** — `[API patterns](references/api-patterns.md)` not full docs
3. **Use scripts for deterministic work** — validation, formatting, computation
4. **Batch MCP calls** — reduce round trips in workflows

---

## Debugging Workflow

### 1. Isolate the Problem

```bash
# Test MCP independently
claude --print "Use [Service] MCP to list projects"

# Test skill triggering
claude --print "When would you use the [skill-name] skill?"

# Test with skill enabled
claude --skill your-skill --print "Your test query"
```

### 2. Check What's Actually Loaded

Add temporary debug to skill:
```markdown
## Debug (remove after testing)
**Loaded:** This skill loaded at {{timestamp}}
**Frontmatter:** {{name}}, {{description}}
```

### 3. Compare With/Without Skill

Run same query in two sessions, compare:
- Tool calls made
- Tokens used
- Output quality
- Errors

### 4. Iterate Description

Most triggering issues are description problems. Edit, re-upload, test.

---

## Common Patterns That Cause Issues

### ❌ Don't Do This
```markdown
## Instructions
Make sure to validate the data properly before proceeding with the API calls.
Handle errors gracefully and retry if needed.
```

### ✅ Do This
```markdown
## CRITICAL: Pre-flight Validation
Before ANY MCP call, run:
```bash
python scripts/preflight.py --project {project_name}
```
This checks: project exists, user has write access, quota available.
Exit code != 0 → STOP, report error to user.

## Workflow
### Step 1: Create Project
Call MCP: `create_project` with validated params.
Save returned `project_id`.

### Step 2: Add Members
For each member in input:
Call MCP: `add_member` with `project_id` and `member_email`.
```

---

## Getting Help

- **General questions:** Claude Developers Discord
- **Bug reports:** GitHub Issues at `anthropics/skills/issues`
- **Include:** Skill name, error message, steps to reproduce, SKILL.md content
- **Skill review:** Use `skill-creator` skill: "Review this skill and suggest improvements"