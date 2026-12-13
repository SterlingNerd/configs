#!/usr/bin/env bash
# common.sh — Shared utilities for project-hygiene scripts
# Source this from any check script: source "$(dirname "$0")/common.sh"

set -euo pipefail

# Detect project root (first parent with .git or current dir)
detect_project_root() {
    local dir="$(pwd)"
    while [[ "$dir" != "/" ]]; do
        if [[ -d "$dir/.git" ]]; then
            echo "$dir"
            return 0
        fi
        dir="$(dirname "$dir")"
    done
    echo "$(pwd)"
}

PROJECT_ROOT="$(detect_project_root)"

# Find Python source files (recursively, excluding venvs and node_modules)
find_python_files() {
    find "$PROJECT_ROOT" -name '*.py' \
        -not -path '*/venv/*' \
        -not -path '*/.venv/*' \
        -not -path '*/node_modules/*' \
        -not -path '*/__pycache__/*' \
        -not -path '*/.git/*' \
        2>/dev/null
}

# Find Python source directories (for tools that need directory input)
find_python_dirs() {
    # Return top-level src/ dirs and test/ dirs, excluding venvs
    find "$PROJECT_ROOT" -type d \( -name 'src' -o -name 'tests' -o -name 'scripts' \) \
        -not -path '*/venv/*' \
        -not -path '*/.venv/*' \
        -not -path '*/node_modules/*' \
        2>/dev/null | head -20
}

# Get Python executable (venv first, then system)
get_python() {
    if [[ -f "$PROJECT_ROOT/.venv/bin/python" ]]; then
        echo "$PROJECT_ROOT/.venv/bin/python"
    elif command -v python3 &>/dev/null; then
        echo "python3"
    else
        echo "python"
    fi
}

# Get pip for the detected Python
get_pip() {
    local py
    py="$(get_python)"
    if [[ -f "$PROJECT_ROOT/.venv/bin/pip" ]]; then
        echo "$PROJECT_ROOT/.venv/bin/pip"
    else
        echo "$py -m pip"
    fi
}

# Check if a tool is available, install if requested
ensure_tool() {
    local tool="$1"
    local pip_package="${2:-$1}"
    
    # Check PATH first
    if command -v "$tool" &>/dev/null; then
        return 0
    fi
    
    # Check venv bin directory
    local venv_bin="$PROJECT_ROOT/.venv/bin"
    if [[ -f "$venv_bin/$tool" ]]; then
        export PATH="$venv_bin:$PATH"
        return 0
    fi
    
    if [[ "${INSTALL_MISSING:-no}" == "yes" ]]; then
        echo "Installing $pip_package..."
        $(get_pip) install --quiet "$pip_package" 2>/dev/null
        if command -v "$tool" &>/dev/null; then
            return 0
        fi
    fi
    
    return 1
}

# Print a section header with language tag
section_header() {
    local check_name="$1"
    local lang="${2:-}"
    local separator="======================================================================"
    
    echo "$separator"
    if [[ -n "$lang" ]]; then
        echo "$check_name ($lang)"
    else
        echo "$check_name"
    fi
    echo "$separator"
}

# Print a finding group header
finding_header() {
    local label="$1"
    local count="$2"
    local separator="──────────────────────────────────────────────────────────────────────"
    
    echo ""
    echo "$label ($count instance(s))"
    echo "$separator"
}

# Print a finding line
finding_line() {
    local location="$1"
    local text="$2"
    echo "  $location  $text"
}

# Count occurrences of a pattern in source files
count_pattern() {
    local pattern="$1"
    local lang="${2:-python}"
    
    case "$lang" in
        python)
            grep -rn "$pattern" $(find_python_files) 2>/dev/null | wc -l
            ;;
        *)
            echo "0"
            ;;
    esac
}

# Run a Python script with the detected Python interpreter
run_py() {
    local script="$1"
    shift
    "$(get_python)" "$script" "$@"
}
