---
name: writing-code
description: >
  Development standards for writing, changing, or reviewing code. Tests come
  first: capture requirements as automated tests before implementation, add both
  positive and negative test coverage for every new feature when the project has a
  test suite, and give numbered manual test steps when automation is not possible.
  Also covers precedence of project conventions over generic best practices,
  simplicity-first implementation, and project work conventions.
  Use for any coding task, bug fix, refactor, or code review.
  For git operations (issues, branches, worktrees, PRs), also invoke the
  github-workflow skill; do not duplicate those commands here.
---

# Writing Code

Standards that apply to every coding task in this workspace. Load the reference
files listed at the end when you need detail.

## The one rule that outranks the rest

**Code is only as good as its automated test coverage.** Tests are the
requirement record. Implementation is recoverable; a missing or wrong test is
not. If you cannot state the requirement as an assertion, you do not yet
understand the requirement — resolve that before writing production code.

## Workflow

**Before you write any code:** if the project uses issues and worktrees, create a
worktree for the issue (`BagsOfSorting-<issue>`) and do all work there. Never
commit directly to `main` unless the project explicitly opts out of the full
worktree + PR flow. Use the `github-workflow` skill for issue, branch, worktree,
and PR operations — do not duplicate those commands here.

1. **Read the existing code and its tests.** Find how this project already tests
   (framework, file layout, naming, fixtures, how to run one test). Copy that.
2. **Write or update tests first** (TDD) whenever the change is testable:
   - red — a failing test that states the requirement
   - green — the smallest implementation that passes it
   - refactor — with the test still green
3. **Implement.** Prefer the boring, readable version.
4. **Run the suite** (the affected tests, then the full suite if it is fast).
   A change is not done until the tests pass and you have run them.
5. **Cover the gap** if the change is not automatable: numbered manual steps.

Skip step 2 only when it genuinely cannot work: pure config, docs, one-off
scripts, exploratory spikes, or a project with no test infrastructure at all.
Say which one you skipped and why.

## Test coverage requirements

When the project has **any** automated test suite, every new feature ships with
both directions:

| Direction | Must cover |
|---|---|
| **Positive** | The documented happy path; each acceptance criterion; representative valid inputs; boundaries (empty, min, max, single item) |
| **Negative** | Invalid input; missing/absent data; wrong type; not-found; unauthorized/forbidden; timeout or failure of a dependency; the error message/exception type callers actually see |

Also required:

- **Bug fix → test first.** Write the test that reproduces the bug, watch it
  fail, then fix. No regression test, no fix merged.
- Test **behavior through the public interface**, not private internals.
- One behavior per test. Name the test after the behavior and the case.
- Tests are part of the change: same PR, same review, same quality bar.
- Never delete, skip, or weaken a test to make the suite pass. A test that
  disagrees with your code is information.
- **Manual tests are a temporary state.** A manual test that passes and can be
  automated becomes an automated test — in this change when feasible, otherwise
  an issue to automate it. The manual list only shrinks.

`references/testing.md` has the case-selection checklist, naming patterns, and
anti-patterns.

## Manual testing

Use when automation is impractical (UI, hardware, third-party account, visual
result). Every manual test is written so a human can run it cold:

```markdown
### Manual test: <what is being verified>

**Precondition:** <the exact starting state the user must reach>

1. <one action per step>
2. ...

**Expected:** <observable result, specific enough to fail>
```

Rules: numbered steps, one action per step, no implied knowledge, the
precondition is reachable from a fresh session, and "Expected" is falsifiable.
Put these in the PR/issue body or the project's docs, not only in chat.

Manual is the fallback, not the plan. Once the manual steps pass, convert them:
automate the behavior the same change covers, and keep the manual version only
for what genuinely needs a human. See `references/testing.md` for the
feasibility test and how to convert each kind of step.

## Standards vs. project conventions

Precedence, highest first:

1. **This project's existing conventions** — neighboring files, linter/formatter
   config, existing test layout, naming, commit style, error-handling style.
2. **Language/ecosystem standards and best practices.**
3. **General preference.**

When 1 and 2 conflict, follow 1 and stay consistent. Do not relitigate the
project's style in a diff. If a convention is actually harmful (it breaks
correctness or safety), raise it as an issue instead of changing it sideways.

`references/conventions.md` shows how to detect conventions before writing.

## Simplicity

Prefer simple, readable, maintainable. Optimization comes later, and only with
a measurement.

- No abstraction, wrapper, option, plugin point, or config nobody asked for.
- No new dependency for a few lines.
- Reuse what the project already has before the standard library, and the
  standard library before new code.
- Complexity needs a named requirement that forces it. If you cannot name it,
  write the simple version.

`references/conventions.md` has the shortest-option ladder.

## Definition of done

- [ ] Requirements expressed as tests (or manual steps, with the reason)
- [ ] Positive **and** negative coverage for new behavior
- [ ] Regression test for a bug fix, seen failing before the fix
- [ ] Suite run and passing
- [ ] Passing manual tests converted to automated tests, or the reason they
      cannot be recorded
- [ ] Matches surrounding conventions; no unrequested abstractions
- [ ] Docs updated where behavior is described
- [ ] Issue/branch/PR follows project conventions

## References

Read these before the relevant work:

| File | Read when |
|---|---|
| `references/testing.md` | Writing tests, choosing cases, TDD order, manual test steps |
| `references/conventions.md` | Detecting project conventions, simplicity ladder, docs/work conventions |
| `references/languages/<lang>.md` | Working in a language that has a reference file |

### Adding a language reference

Copy `references/languages/_template.md` to `references/languages/<lang>.md`
and fill in: test framework + how to run one test and the full suite, file
layout and naming, coverage tool, lint/format/type-check commands, and the
language-specific must-follow standards. Keep it under ~120 lines.
