# Testing

Detail behind the rules in `SKILL.md`.

## Find the project's test setup first

Before writing a single test, answer these from the repo itself:

```bash
# Framework + config
ls; cat package.json pyproject.toml Cargo.toml go.mod 2>/dev/null | grep -iE 'test|pytest|jest|vitest|coverage'
# Existing test layout and naming
find . -path ./node_modules -prune -o \( -name 'test*' -o -name '*test.*' -o -name '*_test.*' -o -name '*spec.*' \) -print | head -30
# How CI runs the suite
ls .github/workflows 2>/dev/null && grep -iE 'test|pytest|npm run|cargo test' .github/workflows/* | head
```

Then mirror what you find: directory, file name pattern, class/function naming,
fixture/helper usage, assertion style, import style. A test that does not fit
the existing layout is a test nobody runs.

If the project has **no** test infrastructure, say so, and offer the smallest
one that works for the language. Do not silently invent a new framework.

## TDD order

1. Write the test that states the requirement in one sentence.
2. Run it. It must fail for the reason you expect (missing behavior, not a typo
   or import error). A test that passes before the implementation is worthless.
3. Write the least code that makes it pass.
4. Refactor both sides with the test green.
5. Add the negative case for the same behavior.

Vertical slices: one requirement → one test → one implementation. Do not write
ten tests, then all the code.

## Choosing cases

For each behavior, pick from this list and skip what does not apply:

**Positive**
- Documented happy path.
- Each acceptance criterion from the issue, one test each.
- Representative valid inputs (typical, small, large).
- Boundaries: empty, zero, one, max, minimum length, off-by-one edges.
- Idempotence / repeat calls, if the behavior claims it.
- Ordering, defaults, and what the caller receives on success.

**Negative**
- Missing argument / empty string / empty collection / null.
- Wrong type or malformed value (bad email, bad date, bad enum member).
- Not found / nonexistent id.
- Unauthorized, forbidden, wrong owner, expired.
- Duplicate / already exists.
- Dependency failure: timeout, connection error, malformed upstream response,
  disk full.
- The exact error type and message a caller sees — callers branch on it.
- Partial failure: does it leave inconsistent state?

**Boundary + negative are where real bugs live.** Happy-path-only suites are
the failure mode to avoid.

## Structure and naming

Arrange-act-assert, three blocks, nothing else.

```
test_<behavior>_when_<condition>_then_<outcome>
TestX_Foo_WhenInputEmpty_ReturnsZero
it("rejects a duplicate email", ...)
```

- One behavior per test. Two assertions about two behaviors → two tests.
- Name states the requirement, so the failing test name is the bug report.
- No logic in tests: no `if`, no loops over cases unless it is a parameterized
  test (`@pytest.mark.parametrize`, `t.Run`, `test.each`).
- Deterministic: no wall-clock dependence, no network, no shared mutable state
  between tests. Fake time, fake clock, local fixtures.
- Fast: unit tests stay in-process; anything that shells out or hits a real
  service is an integration test and is labeled as such.

## What to test, what not to

Test:
- Public API behavior, business rules, validation, error mapping, state
  transitions, data transformations.
- Anything a caller can observe or depend on.

Do not test:
- Private helpers directly — test them through the public path.
- Framework plumbing, getters/setters, trivial delegation.
- Mock behavior. Mocks are for isolating dependencies, not for asserting that a
  collaborator was called three times.

Anti-patterns to reject:
- Tests written after the code as a formality, asserting what the code happens
  to do rather than what it must do.
- Asserting nothing, or asserting only "no exception".
- Snapshot/golden tests for logic that deserves real assertions.
- Deleting or skipping a failing test to get CI green.
- Over-mocking until the test verifies a fiction.

## Coverage

Coverage is a floor, not a goal. Use it to find untested paths, not to hit a
number.

```bash
pytest --cov=<pkg> --cov-report=term-missing
npx vitest run --coverage      # or jest --coverage
go test -cover ./...
cargo llvm-cov
```

Report which branches remain uncovered in the PR body. Uncovered negative
paths are the usual gap.

## Running tests

Always run before declaring done:

```bash
# the affected tests
pytest tests/test_parser.py -x -q
npx vitest run src/parser.test.ts

# then the suite, if it is fast enough
pytest -q
npm test
go test ./...
cargo test
```

If the full suite is broken before your change, say so explicitly and do not
fix unrelated failures inside the same PR unless they block you.

## Manual test steps

For behavior automation cannot reach (UI, hardware, external account, visual
output, one-off verification).

```markdown
### Manual test: export respects the selected date range

**Precondition:** Logged in as an admin on a project that has at least one
completed job in the last 7 days.

1. Open **Settings → Export**.
2. Set range to the last 7 days.
3. Click **Export CSV**.
4. Open the downloaded file.

**Expected:** File named `export-<date>.csv`; rows only for jobs completed
within the range; no rows for jobs outside it.
```

Requirements:
- Numbered steps, one action each, starting from a precondition a reader can
  reach from a fresh session.
- No assumed context ("as usual", "normally", "obviously").
- Expected result is falsifiable — specific enough that a reader can tell pass
  from fail.
- Include the negative manual case too (e.g. "set an empty range → expect an
  inline error, no download").
- Put it in the issue/PR body or project docs, not only in chat.

## Converting manual tests into automated tests

A passing manual test is a verified requirement with no protection: the next
change can break it and nothing will notice. Convert it wherever possible.

**Feasibility test** — automate it if the steps can be expressed as: setup a
state, perform an action, observe a result, without a human judgement call.
If every step is reachable from code and the expected result is checkable by an
assertion, it is automatable.

| Manual step kind | Convert to |
|---|---|
| CLI / API / function behavior | unit or integration test — direct translation, same steps |
| Data or state change ("row appears in export") | integration test against the real store or the project's test DB fixture |
| UI interaction (click, type, navigate) | the project's UI test layer: component test, DOM test, or E2E (Playwright/Cypress/browser) — match what the repo already uses |
| Permission / auth flow | integration test with the test identity fixtures |
| File or artifact produced ("downloaded CSV") | test the produced bytes/content in a temp dir |
| Visual appearance | screenshot/golden test if the project has one; otherwise stays manual and says so |
| Real hardware, third-party account, human perception | stays manual — record why |

**How to do it**

1. Take the manual steps as the test body: precondition → fixture/setup, each
   numbered step → one act call, `Expected` → the assertions.
2. Run the new test against the code the manual test just passed on. It must
   pass for the same reason. If it fails, the manual test was wrong or the test
   is wrong — resolve before deleting anything.
3. Add the negative case the manual run skipped.
4. Then, and only then, drop the manual steps from the PR/issue body, or mark
   them automated:
   `Manual test: export date range → automated in tests/test_export.py::test_export_respects_date_range`.

Keep the conversion in the same change as the manual test, or open an issue
immediately with the steps in it. Do not let a passing manual test ship as the
only coverage for a behavior without a tracked follow-up.

**Ratchet.** The set of manual-only tests in the project decreases over time.
When touching an area that has a manual test list in the docs, convert the ones
your change touches, and note what remains and why.
