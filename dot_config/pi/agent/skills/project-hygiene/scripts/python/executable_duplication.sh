#!/usr/bin/env bash
# duplication.sh — Detect duplicated code patterns in Python projects
# Usage: bash scripts/python/duplication.sh [--min-similarity 0.75]

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/../common.sh"

MIN_SIMILARITY=0.75

while [[ $# -gt 0 ]]; do
    case "$1" in
        --min-similarity) MIN_SIMILARITY="$2"; shift 2 ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

section_header "Code Duplication" python

$(get_python) "$SCRIPT_DIR/duplication.py" "$MIN_SIMILARITY"
