#!/usr/bin/env bash
# complexity.sh — Cyclomatic complexity, nesting depth, and function length checks
# Usage: bash scripts/python/complexity.sh [--threshold N]

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/../common.sh"

THRESHOLD=10  # Max acceptable CC (A or B grade)

while [[ $# -gt 0 ]]; do
    case "$1" in
        --threshold) THRESHOLD="$2"; shift 2 ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

# Ensure radon is available
if ! ensure_tool radon radon; then
    echo "complexity: radon not found. Install with: pip install radon"
    exit 0
fi

PYDIRS="$(find_python_dirs)"
if [[ -z "$PYDIRS" ]]; then
    echo "No Python source directories found."
    exit 0
fi

section_header "Cyclomatic Complexity" python

# Run radon cc
OUTPUT=$(/home/josh/Projects/swe-bench/.venv/bin/radon cc $PYDIRS --show-complexity -s 2>&1 || true)

if [[ -z "$OUTPUT" ]]; then
    echo "No complexity data found."
    exit 0
fi

# Parse radon output: grade LOC file:function - CC(N)
declare -A func_cc
declare -a high_complexity=()
declare -A grade_counts

while IFS= read -r line; do
    # Match lines like: "    F 36:0 run_instance - E (40)"
    if [[ "$line" =~ ^[[:space:]]*([A-F])[[:space:]]+[0-9]+:[0-9]+[[:space:]]+([^[:space:]]+)[[:space:]]+-[[:space:]]+([A-F])[[:space:]]+\(([0-9]+)\) ]]; then
        file_func="${BASH_REMATCH[2]}"
        cc="${BASH_REMATCH[4]}"
        grade="${BASH_REMATCH[3]}"
        
        # Extract just the function name (last component after :)
        func_name=$(echo "$file_func" | awk -F: '{print $NF}')
        file_path=$(echo "$file_func" | sed 's/:[^:]*$//')
        
        func_cc["$func_name"]="$cc"
        grade_counts[$grade]=$(( ${grade_counts[$grade]:-0} + 1 ))
        
        if [[ "$cc" -gt "$THRESHOLD" ]]; then
            high_complexity+=("$file_path:$func_name (CC=$cc, grade=$grade)")
        fi
    fi
done <<< "$OUTPUT"

echo ""
echo "Grade distribution:"
for grade in A B C D E F; do
    count=${grade_counts[$grade]:-0}
    if [[ $count -gt 0 ]]; then
        case "$grade" in
            A) label="A (simple, ≤5)" ;;
            B) label="B (moderate, 6-10)" ;;
            C) label="C (complex, 11-20)" ;;
            D) label="D (too complex, 21-30)" ;;
            E) label="E (dangerous, 31-40)" ;;
            F) label="F (unacceptable, >40)" ;;
        esac
        echo "  $label: $count"
    fi
done

# Print high complexity functions
if [[ ${#high_complexity[@]} -gt 0 ]]; then
    finding_header "Functions exceeding CC=$THRESHOLD" "${#high_complexity[@]}"
    for item in "${high_complexity[@]}"; do
        finding_line "" "$item"
    done
fi

# Print longest functions
echo ""
section_header "Longest Functions (by LOC)" python

LONGEST=$(/home/josh/Projects/swe-bench/.venv/bin/python3 -c "
import re, os

results = []
for root, dirs, files in os.walk('$PROJECT_ROOT'):
    if any(x in root for x in ['venv', '.venv', 'node_modules', '.git']):
        continue
    for f in files:
        if not f.endswith('.py'):
            continue
        path = os.path.join(root, f)
        with open(path) as fh:
            lines = fh.readlines()
        
        defs = []
        for i, line in enumerate(lines):
            m = re.match(r'^(\s*)(class|def)\s+(\w+)', line)
            if m and len(m.group(1)) == 0:
                defs.append((i, m.group(3)))
        
        for idx, (start, name) in enumerate(defs):
            end = defs[idx + 1][0] if idx + 1 < len(defs) else len(lines)
            loc = end - start
            rel_path = os.path.relpath(path, '$PROJECT_ROOT')
            results.append((loc, rel_path, name))

results.sort(key=lambda x: x[0], reverse=True)
for loc, path, func in results[:15]:
    print(f'{loc:4d} {path}:{func}')
")

if [[ -n "$LONGEST" ]]; then
    echo "$LONGEST" | while IFS= read -r line; do
        finding_line "" "$line"
    done
fi
