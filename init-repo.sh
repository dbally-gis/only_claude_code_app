#!/bin/bash
# init-repo.sh — Initialize this project as a git repository.
# Run once after copying the project template.

set -e

PROJECT_NAME=$(basename "$(pwd)")

echo ""
echo "Initializing project: $PROJECT_NAME"
echo "────────────────────────────────────"

# ── Preflight checks ──────────────────────────────────────────────────────────

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1-2)
PYTHON_MAJOR=$(echo "$PYTHON_VERSION" | cut -d'.' -f1)
PYTHON_MINOR=$(echo "$PYTHON_VERSION" | cut -d'.' -f2)

if [[ "$PYTHON_MAJOR" -lt 3 || ("$PYTHON_MAJOR" -eq 3 && "$PYTHON_MINOR" -lt 11) ]]; then
    echo "⚠️  Python 3.11+ is recommended. Found: $(python3 --version)"
    echo "   Proceeding, but some type hints may not work."
fi

echo "✓  Python $(python3 --version | cut -d' ' -f2)"

# Check git is available
if ! command -v git &> /dev/null; then
    echo "❌  git not found. Install git and try again."
    exit 1
fi
echo "✓  git $(git --version | cut -d' ' -f3)"

# Check gh CLI (optional)
GH_AVAILABLE=false
if command -v gh &> /dev/null; then
    GH_AVAILABLE=true
    echo "✓  gh CLI available"
else
    echo "·  gh CLI not found (optional — needed for GitHub push)"
fi

# ── Environment ───────────────────────────────────────────────────────────────

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo ""
    echo "✓  Created .env from .env.example"
    echo "   → Fill in your API keys in .env before running the project."
else
    echo "✓  .env already exists"
fi

# ── Python virtual environment ────────────────────────────────────────────────

if [ ! -d ".venv" ]; then
    echo ""
    echo "Creating Python virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --quiet --upgrade pip
    pip install --quiet -r requirements.txt
    echo "✓  Virtual environment created and base dependencies installed."
    echo "   → Install dev dependencies: pip install -r requirements-dev.txt"
    echo "   → Activate with: source .venv/bin/activate"
else
    echo "✓  .venv already exists"
fi

# ── Git initialization ────────────────────────────────────────────────────────

if [ ! -d ".git" ]; then
    git init
    echo "✓  Git repository initialized"
else
    echo "✓  Git already initialized"
fi

# Install pre-commit hook
if [ -f ".git-hooks/pre-commit" ]; then
    cp .git-hooks/pre-commit .git/hooks/pre-commit
    chmod +x .git/hooks/pre-commit
    echo "✓  Pre-commit hook installed (blocks .env and credential files)"
fi

# Stage tracked files explicitly — NEVER auto-add .env or .tmp/
git add \
    CLAUDE.md AGENTS.md GEMINI.md README.md LICENSE CONTRIBUTING.md \
    .cursorrules .gitignore .editorconfig .env.example \
    requirements.txt requirements-dev.txt pyproject.toml \
    task.md init-repo.sh Makefile \
    src/ directives/ execution/ scripts/ tests/ \
    .tmp/.gitkeep \
    .git-hooks/ \
    .claude/settings.local.json \
    .claude/memory/ \
    knowledge/ 2>/dev/null || true

# Initial commit
git commit -m "chore: initialize project from template

Project: $PROJECT_NAME
Template: project-template (3-layer architecture)
"
echo "✓  Initial commit created"

# ── Claude Code project memory ────────────────────────────────────────────────

echo ""
echo "Linking Claude Code project memory..."
FULL_PATH=$(pwd)
ENCODED_PATH=$(echo "$FULL_PATH" | tr '/' '-' | sed 's/^-//')
SYSTEM_MEM_PARENT="$HOME/.claude/projects/$ENCODED_PATH"
SYSTEM_MEM_LINK="$SYSTEM_MEM_PARENT/memory"

mkdir -p "$SYSTEM_MEM_PARENT"
if [ -L "$SYSTEM_MEM_LINK" ]; then
    echo "✓  Claude memory already linked"
elif [ -d "$SYSTEM_MEM_LINK" ]; then
    echo "⚠️  $SYSTEM_MEM_LINK already exists as a directory."
    echo "   Memory not linked. To enable auto-loading, run:"
    echo "   ln -sfn $(pwd)/.claude/memory $SYSTEM_MEM_LINK"
else
    ln -sfn "$(pwd)/.claude/memory" "$SYSTEM_MEM_LINK"
    echo "✓  Claude memory linked → ~/.claude/projects/$ENCODED_PATH/memory/"
    echo "   .claude/memory/ in this repo will auto-load in every session."
fi

# ── Health check ──────────────────────────────────────────────────────────────

echo ""
echo "Running health check..."
if python3 scripts/health_check.py 2>/dev/null; then
    echo "✓  Health check passed"
else
    echo "⚠️  Health check found issues — review output above and fix before proceeding."
fi

# ── GitHub (optional) ────────────────────────────────────────────────────────

echo ""
if [ "$GH_AVAILABLE" = true ]; then
    read -p "Create private GitHub repository? (y/n): " CREATE_REPO
    if [[ "$CREATE_REPO" == "y" || "$CREATE_REPO" == "Y" ]]; then
        gh repo create "$PROJECT_NAME" --private --source=. --push
        echo ""
        echo "✓  Private repository created and pushed to GitHub."
    else
        echo "Skipped. Run later: gh repo create --private"
    fi
else
    echo "gh CLI not available — skipping GitHub setup."
    echo "Install gh: https://cli.github.com"
fi

echo ""
echo "────────────────────────────────────"
echo "Setup complete: $PROJECT_NAME"
echo ""
echo "Next steps:"
echo "  1. source .venv/bin/activate"
echo "  2. Edit .env with your API keys"
echo "  3. Run bootstrap: tell Claude 'bootstrap this project' and describe your vision"
echo "     → It will populate knowledge/context.md AND .claude/memory/project_context.md"
echo "  4. make help   ← see all available commands"
echo ""
