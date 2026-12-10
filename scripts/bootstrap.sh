#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "Bootstrapping Tagent:"
echo "  $PROJECT_ROOT"
echo

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

check_required_command() {
    local command_name="$1"

    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "ERROR: Required command not found: $command_name"
        exit 1
    fi

    echo "✓ $command_name: $("$command_name" --version 2>&1 | head -n 1)"
}

check_optional_command() {
    local command_name="$1"

    if command -v "$command_name" >/dev/null 2>&1; then
        echo "✓ $command_name: $("$command_name" --version 2>&1 | head -n 1)"
    else
        echo "○ $command_name not found; install it only if Tagent needs it"
    fi
}

check_path() {
    local path="$1"

    if [[ -e "$path" ]]; then
        echo "✓ $path"
    else
        echo "○ Missing: $path"
    fi
}

# ------------------------------------------------------------
# Required development tools
# ------------------------------------------------------------

echo "Checking required development tools..."
check_required_command git
check_required_command uv
# jq is required by the Claude Code safety hooks in .claude/hooks/, which
# block all guarded actions when it is missing.
check_required_command jq

# ------------------------------------------------------------
# Optional development tools
# ------------------------------------------------------------

echo
echo "Checking optional development tools..."
check_optional_command claude
check_optional_command docker

# ------------------------------------------------------------
# Project configuration
# ------------------------------------------------------------

echo
echo "Checking project configuration..."

if [[ ! -f "pyproject.toml" ]]; then
    echo "ERROR: pyproject.toml was not found:"
    echo "  $PROJECT_ROOT"
    exit 1
fi

echo "✓ pyproject.toml"

# ------------------------------------------------------------
# Secrets and model-provider configuration
# ------------------------------------------------------------

echo
echo "Checking local credential configuration..."

if [[ -f ".env" ]]; then
    echo "✓ .env exists locally"
    echo "  Confirm that it remains untracked and contains no committed secrets."
else
    echo "○ .env not found"
    echo "  This is expected if credentials are supplied by the shell or another"
    echo "  approved credential mechanism."
fi

# Provider credentials are intentionally not required during bootstrap.
# Tagent may use different model providers under different experimental
# configurations, and deterministic development should not require live APIs.

if [[ -n "${OPENROUTER_API_KEY:-}" ]]; then
    echo "✓ OPENROUTER_API_KEY is available"
else
    echo "○ OPENROUTER_API_KEY is not currently available (OK)"
fi

# ------------------------------------------------------------
# Python environment
# ------------------------------------------------------------

echo
echo "Synchronizing the Python environment..."
uv sync

echo
echo "Verifying Python..."

PYTHON_VERSION="$(uv run python -c \
    'import sys; print(".".join(map(str, sys.version_info[:3])))')"

echo "✓ Python $PYTHON_VERSION"

uv run python -c '
import sys

required = (3, 12)

if sys.version_info < required:
    raise SystemExit(
        f"ERROR: Tagent requires Python >= {required[0]}.{required[1]}; "
        f"found {sys.version_info.major}.{sys.version_info.minor}."
    )
'

if [[ -d ".venv" ]]; then
    echo "✓ .venv exists"
else
    echo "ERROR: uv sync completed but .venv was not created"
    exit 1
fi

# ------------------------------------------------------------
# Git — read-only inspection only
# ------------------------------------------------------------

echo
echo "Checking Git..."

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "✓ Git repository detected"

    BRANCH="$(git branch --show-current 2>/dev/null || true)"

    if [[ -n "$BRANCH" ]]; then
        echo "✓ Current branch: $BRANCH"
    fi

    if [[ -n "$(git status --short)" ]]; then
        echo "○ Working tree contains changes:"
        git status --short
    else
        echo "✓ Working tree is clean"
    fi
else
    echo "○ This directory is not currently recognized as a Git working tree"
fi

echo "  Git state-changing operations remain researcher-controlled."

# ------------------------------------------------------------
# Authoritative project documents
# ------------------------------------------------------------

echo
echo "Checking core Tagent documents..."

check_path README.md
check_path MISSION.md
check_path REQUIREMENTS.md
check_path STANDARDS.md
check_path SECURITY.md
check_path DEBUG.md
check_path SETUP.md
check_path CLAUDE.md
check_path TASKS.md
check_path STATUS.md
check_path CHANGELOG.md

# ------------------------------------------------------------
# Research and design references
# ------------------------------------------------------------

echo
echo "Checking Tagent research and design references..."

check_path docs/design
check_path docs/readings
check_path docs/UV_CHEATSHEET.md

# ------------------------------------------------------------
# Project structure
# ------------------------------------------------------------

echo
echo "Checking Tagent project structure..."

check_path data
check_path src
check_path tests
check_path scripts

if [[ -d "data" ]]; then
    check_path data/raw
    check_path data/interim
    check_path data/processed
    check_path data/splits
    check_path data/schemas
fi

if [[ -d "tests" ]]; then
    check_path tests/unit
    check_path tests/integration
    check_path tests/test.py
    check_path tests/grader.py
    check_path tests/graderUtil.py
fi

# ------------------------------------------------------------
# VS Code and Claude Code configuration
# ------------------------------------------------------------

echo
echo "Checking development configuration..."

check_path .vscode/settings.json
check_path .vscode/extensions.json
check_path .vscode/launch.json
check_path tagent01.code-workspace
check_path .claude

# ------------------------------------------------------------
# Completion
# ------------------------------------------------------------

echo
echo "Bootstrap complete."

echo
echo "Recommended next steps:"
echo "  1. Review STATUS.md and TASKS.md."
echo "  2. Open tagent01.code-workspace in VS Code."
echo "  3. Run deterministic tests when available:"
echo "       uv run pytest"
echo "  4. Use tests/test.py for interactive debugging when available."
echo "  5. Implement and evaluate A1 incrementally."
echo
echo "Researchers remain responsible for reviewing changes and performing"
echo "all Git state-changing operations."
