#!/usr/bin/env bash
# logic.sh — Detect double negatives, confusing logic, and inverted control flow
# Usage: bash scripts/python/logic.sh

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/../common.sh"

section_header "Logic Clarity" python

$(get_python) "$SCRIPT_DIR/logic.py"
