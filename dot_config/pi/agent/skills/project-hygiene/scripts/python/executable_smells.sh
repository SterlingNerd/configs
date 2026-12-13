#!/usr/bin/env bash
# smells.sh — Code smell detection: magic numbers, hardcoded paths, long params, etc.
# Usage: bash scripts/python/smells.sh [--ignore-magic]

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/../common.sh"

section_header "Code Smells" python

$(get_python) "$SCRIPT_DIR/smells.py" "$@"
