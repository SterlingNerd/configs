#!/usr/bin/env bash
# run-all.sh — Run all hygiene checks for all detected languages
# Usage: bash scripts/run-all.sh [language] [--fix] [--ignore-magic]

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/common.sh"

TARGET_LANG="${1:-}"
FIX=false
IGNORE_MAGIC=false

shift 2>/dev/null || true
while [[ $# -gt 0 ]]; do
    case "$1" in
        --fix) FIX=true; shift ;;
        --ignore-magic) IGNORE_MAGIC=true; shift ;;
        *) TARGET_LANG="$1"; shift ;;
    esac
done

# Auto-detect languages present in the project
detect_languages() {
    local langs=()
    
    if find "$PROJECT_ROOT" -name '*.py' -not -path '*/venv/*' -not -path '*/.venv/*' -not -path '*/node_modules/*' 2>/dev/null | grep -q .; then
        langs+=("python")
    fi
    
    if find "$PROJECT_ROOT" -name '*.rs' -not -path '*/target/*' 2>/dev/null | grep -q .; then
        langs+=("rust")
    fi
    
    if find "$PROJECT_ROOT" -name '*.go' -not -path '*/vendor/*' 2>/dev/null | grep -q .; then
        langs+=("go")
    fi
    
    if find "$PROJECT_ROOT" -name '*.ts' -not -path '*/node_modules/*' 2>/dev/null | grep -q .; then
        langs+=("typescript")
    fi
    
    echo "${langs[@]}"
}

if [[ -z "$TARGET_LANG" ]]; then
    LANGS=($(detect_languages))
else
    LANGS=("$TARGET_LANG")
fi

if [[ ${#LANGS[@]} -eq 0 ]]; then
    echo "No supported language files found in $PROJECT_ROOT"
    exit 0
fi

echo "Project: $PROJECT_ROOT"
echo "Languages: ${LANGS[*]}"
echo ""

for lang in "${LANGS[@]}"; do
    lang_dir="$SCRIPT_DIR/$lang"
    
    if [[ ! -d "$lang_dir" ]]; then
        echo "No hygiene checks available for '$lang'."
        echo ""
        continue
    fi
    
    # Run each check script in the language directory
    for check_script in "$lang_dir"/*.sh; do
        if [[ ! -f "$check_script" ]]; then
            continue
        fi
        
        check_name=$(basename "$check_script" .sh)
        
        # Build args
        args=()
        if [[ "$FIX" == "true" && "$check_name" == "pep8" ]]; then
            args+=("--fix")
        fi
        if [[ "$IGNORE_MAGIC" == "true" && "$check_name" == "smells" ]]; then
            args+=("--ignore-magic")
        fi
        
        echo ""
        bash "$check_script" "${args[@]}"
    done
done

echo ""
echo "Done."
