#!/usr/bin/env bash
# pep8.sh — PEP 8 style checks for Python projects
# Usage: bash scripts/python/pep8.sh [--fix] [--max-line-length N]

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/../common.sh"

FIX=false
MAX_LINE_LENGTH=120

while [[ $# -gt 0 ]]; do
    case "$1" in
        --fix) FIX=true; shift ;;
        --max-line-length) MAX_LINE_LENGTH="$2"; shift 2 ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

# Ensure pycodestyle is available
PYCODESTYLE="pycodestyle"
if ! command -v pycodestyle &>/dev/null; then
    if [[ -f "$PROJECT_ROOT/.venv/bin/pycodestyle" ]]; then
        PYCODESTYLE="$PROJECT_ROOT/.venv/bin/pycodestyle"
    elif ensure_tool pycodestyle pycodestyle; then
        : # already in PATH
    else
        echo "pep8: pycodestyle not found. Install with: pip install pycodestyle"
        exit 0
    fi
fi

PYDIRS="$(find_python_dirs)"
if [[ -z "$PYDIRS" ]]; then
    echo "No Python source directories found."
    exit 0
fi

section_header "Style Checks (PEP 8)" python

# Run pycodestyle
OUTPUT=$($PYCODESTYLE \
    --max-line-length="$MAX_LINE_LENGTH" \
    --show-source \
    $PYDIRS 2>&1 || true)

if [[ -z "$OUTPUT" ]]; then
    echo "No PEP 8 violations found."
    exit 0
fi

# Categorize violations using grep for reliability
# Extract all violation codes and their counts
declare -A violation_counts

while IFS= read -r code; do
    [[ -z "$code" ]] && continue
    violation_counts[$code]=$(( ${violation_counts[$code]:-0} + 1 ))
done < <(echo "$OUTPUT" | grep -oE '[A-Z][0-9]{3}' || true)

# Print summary by code
for code in $(echo "${!violation_counts[@]}" | tr ' ' '\n' | sort); do
    count=${violation_counts[$code]}
    
    case "$code" in
        E501) label="Line too long" ;;
        E401) label="Multiple imports on one line" ;;
        E402) label="Import not at top of file" ;;
        E302) label="Expected 2 blank lines" ;;
        E303) label="Too many blank lines" ;;
        W292) label="No newline at end of file" ;;
        W293) label="Blank line contains whitespace" ;;
        W391) label="Blank line at end of file" ;;
        F841) label="Local variable assigned but never used" ;;
        *) label="Error $code" ;;
    esac
    
    finding_header "$label" "$count"
    
    # Print matching lines from output
    echo "$OUTPUT" | grep -E "^[^:]+:[0-9]+:[0-9]+: $code " | while IFS= read -r line; do
        file_path=$(echo "$line" | cut -d: -f1)
        line_num=$(echo "$line" | cut -d: -f2)
        code_text=$(echo "$line" | sed 's/.*: [A-Z][0-9]*: //')
        short_path=$(python3 -c "import os; print(os.path.relpath('$file_path', '$PROJECT_ROOT'))" 2>/dev/null || echo "$file_path")
        finding_line "${short_path}:${line_num}" "$code_text"
    done || true
done

# Auto-fix if requested
if [[ "$FIX" == "true" ]]; then
    echo ""
    echo "Auto-fixing line length and import issues..."
    $PYCODESTYLE --fix $PYDIRS 2>/dev/null || true
    echo "Done. Review changes with: git diff"
fi
