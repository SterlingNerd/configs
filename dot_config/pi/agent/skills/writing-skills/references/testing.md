# Skill Testing Guide

---

## 1. Triggering Tests

Run these **before** functional tests. A skill that doesn't trigger is useless.

### Test Matrix

| Test Case | Query | Expected | Notes |
|-----------|-------|----------|-------|
| Obvious | "Help me set up a ProjectHub workspace" | ✅ Triggers | Direct match |
| Paraphrased | "I need to create a project in ProjectHub" | ✅ Triggers | Different wording |
| File trigger | "Process this .fig file" | ✅ Triggers | File upload context |
| Negative 1 | "What's the weather in San Francisco?" | ❌ No trigger | Unrelated domain |
| Negative 2 | "Help me write Python code" | ❌ No trigger | Different skill territory |
| Negative 3 | "Create a spreadsheet" | ❌ No trigger | Unless skill handles sheets |

### How to Run

1. Start fresh conversation
2. Ask each query
3. Observe: Does skill load? (Check system prompt / skill indicator)
4. Record results

### Debugging Triggering

Ask Claude directly:
> "When would you use the [skill-name] skill?"

Claude will quote your description. If it's missing key triggers, revise the description.

---

## 2. Functional Tests

Test the actual workflow execution.

### Test Case Template

```markdown
## Test: [Name]
**Given:** [Initial state / inputs]
**When:** [Skill executes workflow]
**Then:**
- [ ] Expected output 1
- [ ] Expected output 2
- [ ] No API errors
- [ ] Error handling works for [specific failure]
```

### Example Test Cases

| Test | Given | When | Then |
|------|-------|------|------|
| Happy path | Valid project name, 5 tasks | Create sprint | Sprint created, 5 tasks linked, no errors |
| Missing input | Empty project name | Create sprint | Validation error, helpful message |
| MCP failure | Valid input, Linear down | Create sprint | Graceful error, rollback partial work |
| Edge: max tasks | Project with 100 tasks | Create sprint | Handles pagination, all tasks processed |
| Edge: empty project | Project with 0 tasks | Create sprint | Creates empty sprint, warns user |

---

## 3. Performance Comparison

Prove the skill improves results vs. baseline (no skill).

### Metrics to Capture

| Metric | Without Skill | With Skill | Target |
|--------|---------------|------------|--------|
| Tool calls | | | Fewer |
| Tokens consumed | | | Less |
| Failed API calls | | | 0 |
| User corrections | | | 0 |
| Time to result | | | Faster |

### How to Measure

1. **Same task, two sessions**: One with skill enabled, one without
2. **Count manually** or use conversation export
3. **Run 3-5 times** each to account for variance
4. **Record averages**

---

## 4. Iteration Checklist

After each test session, check for these signals:

### Undertriggering
- [ ] Skill didn't load for obvious task
- [ ] Had to manually enable skill
- [ ] User asked "why didn't you use the skill?"
- **Fix:** Add trigger phrases, be more specific in description

### Overtriggering
- [ ] Skill loaded for unrelated query
- [ ] User said "that's not what I asked for"
- [ ] Had to disable skill
- **Fix:** Add negative triggers ("Do NOT use for..."), narrow scope

### Instructions Ignored
- [ ] Skill loaded but skipped steps
- [ ] Output missing validation
- [ ] User had to say "you forgot to..."
- **Fix:** Shorten instructions, add `## CRITICAL` headers, use numbered steps, repeat key points

### MCP/Tool Failures
- [ ] Skill loaded but tools errored
- [ ] "Connection refused" or "401" errors
- [ ] Wrong tool names called
- **Fix:** Verify MCP connection, test tools directly, check tool name casing

---

## 5. Automated Testing (Optional)

For skills used in production or by teams, consider scripted tests.

### Simple Bash Test Runner

```bash
#!/bin/bash
# test_skill.sh

SKILL_NAME="your-skill-name"
TEST_CASES=(
  "obvious:Help me set up a ProjectHub workspace"
  "paraphrased:I need to create a project in ProjectHub"
  "negative:What's the weather?"
)

for test in "${TEST_CASES[@]}"; do
  IFS=':' read -r name query <<< "$test"
  echo "Testing: $name"
  echo "$query" | claude --skill "$SKILL_NAME" --print 2>&1 | grep -q "skill.*loaded" && echo "  ✅ Triggered" || echo "  ❌ Did not trigger"
done
```

### Using skill-creator for Review

```bash
# Ask skill-creator to review your skill
claude --skill skill-creator --print "Review my skill at ./my-skill-name and suggest improvements"
```

---

## 6. Test Data & Fixtures

Store test fixtures in `references/test-data/` or `assets/test-data/`.

```
your-skill/
├── SKILL.md
├── scripts/
├── references/
│   └── test-data/
│       ├── valid-project.json
│       ├── empty-project.json
│       └── max-tasks-project.json
└── assets/
    └── templates/
        └── report-template.md
```

Reference in tests:
```markdown
**Given:** Project data from `references/test-data/valid-project.json`
```

---

## 7. Regression Testing

When fixing bugs or adding features:

1. **Add test case for the bug** — write the test that reproduces it
2. **Watch it fail** — confirm the bug exists
3. **Fix the skill** — make the change
4. **Watch it pass** — confirm fix works
5. **Run full suite** — ensure no regressions

### Bug Fix Template

```markdown
## Regression Test: [Bug Description]
**Bug:** [What went wrong]
**Test:** 
- Given: [Specific conditions]
- When: [Skill runs]
- Then: [Correct behavior, not the bug]
**Status:** ✅ Passing (was failing before fix)
```

---

## 8. Release Checklist

Before publishing a new version:

- [ ] All triggering tests pass
- [ ] All functional tests pass
- [ ] Performance comparison shows improvement
- [ ] No undertriggering signals
- [ ] No overtriggering signals
- [ ] Instructions followed in manual test
- [ ] Error handling tested
- [ ] Version bumped in metadata
- [ ] Changelog updated (if public)
- [ ] README updated (repo-level, not in skill folder)