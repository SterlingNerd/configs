# Global agent context

This file is lightweight by design. It sets cross-project defaults and points
to the skills that own each domain. It is not a fact cache — facts belong in
the project's `agents.md` or `docs/`, and procedures belong in the skills.

## Default assumption: full workflow

Unless the project explicitly opts out, every coding task follows the full
flow: issue → worktree → PR → merge → deploy. Never commit directly to `main`
unless the project says otherwise.

## Which skill to invoke

| Task | Skill | What it owns |
|------|-------|--------------|
| Writing, changing, reviewing code | `writing-code` | Tests, conventions, simplicity, definition of done |
| Git/GitHub (issues, branches, worktrees, PRs, CI) | `github-workflow` | `gh` CLI commands, worktree lifecycle, PR linking |
| Deploying BagsOfSorting to game machines | `deploy-operations` | `deploy.sh`, `retrieve.sh`, `cleanup.sh`, worktree naming |
| Manual in-game tests for BagsOfSorting | `bos-test-capture` | `/bos test` entries, run sheets, capture ingest |
| Debugging WoW addons on Forever | `debugging-wow-addons` | Taint errors, bisecting, live-client diagnosis |
| Forever client API facts | `wow-forever-api` | What APIs exist, what they return, measured behavior |
| Dotfile management (chezmoi) | `chezmoi` | `chezmoi push/pull/add` workflows |
| Prose meant to be read by a human (docs, READMEs, replies) | `unslop` + `technical-writing` | Always apply both any time prose is expected to be read by a human |

Invoke the skill that owns the domain. Do not duplicate its content into
`agents.md` or into a project file.

## Project-specific facts live in the project

Each project's `agents.md` (or equivalent) holds only what is specific to
that project: naming, paths, API quirks, SavedVariables shape, local game
machine paths. Everything generic belongs in a skill above.
