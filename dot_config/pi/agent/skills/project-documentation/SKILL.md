---
name: project-documentation
description: >
  Enforces documentation tense standards. Documentation must use present/future tense
  to describe the current state of the project. Past tense ("changed from", "was",
  "previously") is noise — git history captures changes.
---

# Project Documentation Standards

## Core Rule: Present/Future Tense Only

**Documentation describes what the project *is* and *does*, not what it *was*.**

| ✅ Use | ❌ Avoid |
|--------|----------|
| "The API returns..." | "The API was changed to return..." |
| "This function validates..." | "This function used to validate..." |
| "Configuration options include..." | "We added configuration options..." |
| "The system will retry..." | "The system now retries..." |

## Why

- **Git history exists** — `git log`, `git blame`, `git show` capture every change with context
- **Readers care about now** — someone reading docs wants to understand current behavior
- **Noise reduction** — migration stories, "previously", "changed from" clutter the signal
- **Maintenance burden** — past-tense notes rot; they're never updated when the next change lands

## Explicit Exception

Past tense is allowed **only** in:
- `CHANGELOG.md` / release notes — these *are* historical records
- Explicit "Migration Guide" sections labeled as such
- `ARCHITECTURE.md` decision records (ADRs) documenting *why* a choice was made at a point in time

## Enforcement

When writing or editing any `.md` file (except `CHANGELOG.md`):

1. **Search for past-tense markers**: `was`, `were`, `used to`, `previously`, `changed from`, `migrated from`, `replaced`, `old`, `legacy`, `deprecated` (unless marking current deprecation)
2. **Rewrite in present/future**: "The cache *stores* responses" not "The cache *was changed to store* responses"
3. **Delete migration context** — if a reader needs it, they'll check git

## Examples

### ❌ Bad
> The authentication module **was refactored** to use JWT. It **previously used** session cookies. The old cookie-based approach **had issues with** scaling.

### ✅ Good
> The authentication module **uses** JWT. Session cookies **are not supported**.

### ❌ Bad
> **Changed from** a monolithic config file **to** environment variables.

### ✅ Good
> Configuration **loads from** environment variables.

### ❌ Bad
> This function **used to return** a Promise but **now returns** a Result type.

### ✅ Good
> This function **returns** a Result type.

---

*Applied automatically when the agent writes or reviews documentation.*