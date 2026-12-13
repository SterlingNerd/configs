---
name: project-hygiene
description: >
  Multi-language project health checks. Runs linting, complexity, duplication,
  logic clarity, and code smell scans per language. Use when the user asks for
  a project audit, code hygiene check, or "scan this repo". Supports --fix for
  auto-fixable issues. Extensible to new languages via scripts/<lang>/ directory.
---

# Project Hygiene

Multi-language project health checks. Organized by language with shared infrastructure.

## Structure

```
project-hygiene/
├── SKILL.md
├── scripts/
│   ├── common.sh          # Shared utilities (tool detection, venv handling)
│   ├── run-all.sh         # Top-level entry point — runs all enabled languages
│   └── <lang>/            # One directory per language
│       ├── style.sh       # Style/lint checks (PEP 8 for Python)
│       ├── complexity.sh  # Cyclomatic complexity, nesting, function length
│       ├── duplication.sh # Repeated patterns, boilerplate, copy-paste
│       ├── logic.sh       # Double negatives, inverted control flow, confusing booleans
│       └── smells.sh      # Magic numbers, hardcoded paths, TODOs, mutable defaults, etc.
```

## Usage

```bash
# Run all checks on all languages found in the project
cd /path/to/project && bash scripts/run-all.sh

# Run a single language's full scan
bash scripts/run-all.sh python

# Run a single check for a language
bash scripts/python/complexity.sh

# Auto-fix what's fixable (language-specific)
bash scripts/python/style.sh --fix

# Output to file
bash scripts/run-all.sh > /tmp/audit.txt
```

## Supported Languages

| Language | Directory | Tools Used | Checks Available |
|----------|-----------|------------|-----------------|
| **Python** | `python/` | pycodestyle, radon | style, complexity, duplication, logic, smells |
| Rust | `rust/` | clippy, rustc | (planned) |
| Go | `go/` | golangci-lint, gocyclo | (planned) |
| TypeScript | `typescript/` | eslint, complexity-eslint | (planned) |

## Prerequisites

Each language has its own prerequisites. The scripts detect available tools and skip checks for missing ones.

### Python
- `pycodestyle` — style/lint checking
- `radon` — cyclomatic complexity analysis

If not installed, the script attempts to use a venv at `.venv/` or falls back to system Python.

## Output Format

Each check outputs structured findings:

```
======================================================================
CHECK NAME (python)
======================================================================

Finding type (N instance(s))
──────────────────────────────────────────────────────────────────────
  file.py:42  code line with issue
```

Findings are grouped by category with counts. Low-impact findings that are intentional are noted as such.

## Auto-Fixable Issues

| Check | Language | Auto-fix |
|-------|----------|----------|
| Style line length | Python | `--fix` wraps long lines |
| Import ordering | Python | `--fix` sorts imports |

Other issues require manual review and refactoring.

## Adding a New Language

1. Create `scripts/<lang>/` directory
2. Implement check scripts following the naming convention (`style.sh`, `complexity.sh`, etc.)
3. Each script should:
   - Source `../common.sh` for shared utilities
   - Detect its language's toolchain (skip if tools missing)
   - Output findings in the same structured format
   - Accept `--fix` flag if auto-fixable
4. Add the language to the table in this SKILL.md

The `run-all.sh` script auto-discovers language directories, so no central registration is needed.
