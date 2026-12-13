# Conventions

Detail behind the rules in `SKILL.md`.

## Precedence

1. This project's existing conventions
2. Language/ecosystem standards and best practices
3. General preference

Standards are the default. The project overrides them. Consistency inside one
codebase beats being technically correct in isolation.

## Detect conventions before writing

Read the neighbors of the file you are about to change:

```bash
# Style/tooling config the project already committed
ls -a | grep -E '\.(eslintrc|prettierrc|editorconfig|ruff|pyproject|golangci|clippy)|\.(eslintrc|prettier)'
find . -maxdepth 2 -name '.editorconfig' -o -maxdepth 2 -name '*.toml' -o -maxdepth 2 -name '.eslintrc*'

# How similar code looks today
rg -n 'def |function |func |pub fn' src | head -20        # naming + signature style
rg -n 'raise|throw|return Err|Result|Err\(' src | head -20 # error-handling style
rg -n '^import|^use ' src | head -20                        # import ordering/style

# Commit + branch + PR conventions
git log --oneline -20
git log --format='%s' -30 | grep -oE '^[a-z]+(\([^)]*\))?!?:' | sort -u   # conventional commits?
gh pr list --limit 15 --json title,headRefName,labels        # branch + title + label patterns

# Docs layout
ls docs 2>/dev/null; find . -maxdepth 2 -name '*.md' -not -path './node_modules/*'
```

Copy from the closest analogue: a sibling module, an adjacent test file, the
nearest existing feature. If the project has both a dominant style and an
outlier, follow the dominant one.

Things to match explicitly: naming (snake/camel/Pascal), file layout, error
handling and error types, logging, import ordering, comment density, test
naming, commit message format, branch naming, label names.

## Simplicity ladder

Take the first option that fully works:

1. Does it need to exist? Skip unrequested features, options, flexibility.
2. Already in this codebase (helper, component, service, pattern)? Use it the
   way the surrounding code uses it.
3. Standard library or a platform feature? Use it.
4. An installed dependency? Use it. Never add a dependency for a few lines.
5. One line a reader gets at a glance? One line.
6. Otherwise the minimum that works.

Not on the ladder: new abstraction, wrapper class, interface with one
implementation, config flag, plugin system, "for later" code. Each needs a
named requirement that forces it.

Optimization comes later, and only with a measurement: profile or benchmark
first, then change one thing, then measure again. Readability is the default
until a number says otherwise.

Comments explain a why the code cannot show, in one line. No comments that
restate the code.

## Docs

- Behavior descriptions live where the project already documents them (`docs/`,
  module README, docstrings). Update them in the same change when behavior
  changes.
- Write docs in present/future tense — see the `project-documentation` skill.
- Design decisions that will be re-litigated get a short record in the project's
  docs/ADR location, with the requirement that forced the choice.
- Public API changes update the example, not only the reference section.

## Work conventions

Follow the project's existing flow; use the `github-workflow` skill for commands.

- **Issue first** for anything non-trivial. The issue carries the problem, the
  acceptance criteria checklist, and the manual test steps if needed. Those
  criteria become the tests.
- **Worktree + branch** for issue work, named `<type>/<description>`
  (`feature/`, `fix/`, `refactor/`, `test/`, `chore/`). Ad-hoc requests do not
  need one.
- **Commit messages** in the project's format, linking the issue
  (`Closes #42`, `Refs #42`).
- **PR body**: what changed, how requirements are captured (test names or
  manual steps), coverage gaps, and `Closes #NN`.
- **CI must be green** before asking for review; run the suite locally first.
- Docs go in the project's docs location, not in the PR description only.

## When a convention is wrong

If an existing convention causes defects or blocks correctness: do not change
it sideways inside a feature diff. Open an issue with the failing case, then
change it in its own branch with its own tests. Style-only disagreements are not
worth an issue.
