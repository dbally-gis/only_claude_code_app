#!/usr/bin/env python3
"""
health_check.py — Project structure and safety validator.

Run at any time to audit project integrity. Exit 0 = healthy, 1 = issues found.

Usage:
    python3 scripts/health_check.py
    python3 scripts/health_check.py --strict   # fail on warnings too
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

PASS = "\033[92m✓\033[0m"
FAIL = "\033[91m✗\033[0m"
WARN = "\033[93m⚠\033[0m"
INFO = "\033[94m·\033[0m"
FIXED = "\033[96m⚒\033[0m"


def check(label: str, ok: bool, message: str = "", warning: bool = False) -> bool:
    """Print a check result. Returns True if passed."""
    icon = PASS if ok else (WARN if warning else FAIL)
    suffix = f"  {message}" if message else ""
    print(f"  {icon}  {label}{suffix}")
    return ok


def section(title: str) -> None:
    print(f"\n{title}")
    print("─" * 50)


# ── Required files ────────────────────────────────────────────────────────────

def check_required_files() -> list[bool]:
    section("Required Files")
    required = [
        "AGENTS.md",
        "CLAUDE.md",
        ".env.example",
        ".gitignore",
        "requirements.txt",
        "task.md",
        "Makefile",
        "knowledge/INDEX.md",
        "knowledge/SESSION.md",
        "knowledge/ERRORS.md",
        "knowledge/DECISIONS.md",
        "knowledge/context.md",
        "directives/_template.md",
        "execution/_template.py",
        "tests/_template_test.py",
    ]
    results = []
    for f in required:
        path = PROJECT_ROOT / f
        results.append(check(f, path.exists(), "" if path.exists() else "MISSING"))
    return results


# ── Environment setup ─────────────────────────────────────────────────────────

def check_env() -> list[bool]:
    section("Environment")
    results = []

    env_path = PROJECT_ROOT / ".env"
    env_example = PROJECT_ROOT / ".env.example"

    results.append(check(".env exists", env_path.exists(), "run: cp .env.example .env" if not env_path.exists() else ""))

    if not env_path.exists() and getattr(check_env, "fix_enabled", False):
        if env_example.exists():
            try:
                env_path.write_text(env_example.read_text())
                print(f"  {FIXED}  Created .env from .env.example")
                results[-1] = True # Mark as passed after fix
            except Exception as e:
                print(f"  {WARN}  Failed to create .env: {e}")

    if env_path.exists() and env_example.exists():
        example_keys = {
            line.split("=")[0].strip()
            for line in env_example.read_text().splitlines()
            if line.strip() and not line.startswith("#") and "=" in line
        }
        env_keys = {
            line.split("=")[0].strip()
            for line in env_path.read_text().splitlines()
            if line.strip() and not line.startswith("#") and "=" in line
        }
        missing_keys = example_keys - env_keys
        if missing_keys:
            results.append(check(".env has all keys from .env.example", False, f"missing: {', '.join(sorted(missing_keys))}"))
        else:
            results.append(check(".env has all keys from .env.example", True))

    venv = PROJECT_ROOT / ".venv"
    results.append(check(".venv exists", venv.exists(), "run: python3 -m venv .venv" if not venv.exists() else ""))

    return results


# ── Secrets safety ────────────────────────────────────────────────────────────

def check_secrets() -> list[bool]:
    section("Secrets Safety")
    results = []

    # Check if git is initialized
    git_dir = PROJECT_ROOT / ".git"
    if not git_dir.exists():
        results.append(check("git initialized", False, "run: git init"))
        return results

    results.append(check("git initialized", True))

    # Check .env is not staged/committed
    try:
        staged = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=PROJECT_ROOT, capture_output=True, text=True
        ).stdout.splitlines()
        env_staged = any(".env" == Path(f).name and f != ".env.example" for f in staged)
        results.append(check(".env not staged for commit", not env_staged,
                             "DANGER: run 'git reset HEAD .env'" if env_staged else ""))

        # Check .env not in committed history
        committed = subprocess.run(
            ["git", "log", "--all", "--full-history", "--", ".env"],
            cwd=PROJECT_ROOT, capture_output=True, text=True
        ).stdout
        results.append(check(".env not in git history", not committed.strip(),
                             "DANGER: .env was committed — rotate all secrets immediately" if committed.strip() else ""))
    except FileNotFoundError:
        results.append(check("git available", False, "git not found in PATH"))

    # Scan for hardcoded secrets patterns
    dangerous_patterns = [
        (r'sk-[a-zA-Z0-9]{20,}', "OpenAI API key pattern"),
        (r'AKIA[0-9A-Z]{16}', "AWS access key pattern"),
        (r'ghp_[a-zA-Z0-9]{36}', "GitHub PAT pattern"),
    ]
    found_secrets = []
    for pattern, label in dangerous_patterns:
        try:
            result = subprocess.run(
                ["grep", "-r", "--include=*.py", "--include=*.ts", "--include=*.js",
                 "-l", "-E", pattern, str(PROJECT_ROOT / "src"),
                 str(PROJECT_ROOT / "execution")],
                capture_output=True, text=True
            )
            if result.stdout.strip():
                found_secrets.append(f"{label} in {result.stdout.strip()}")
        except Exception:
            pass
    results.append(check("No hardcoded secret patterns in src/execution/", not found_secrets,
                          "; ".join(found_secrets) if found_secrets else ""))

    return results


# ── Knowledge system ──────────────────────────────────────────────────────────

def check_knowledge() -> list[bool]:
    section("Knowledge System")
    results = []

    knowledge = PROJECT_ROOT / "knowledge"

    # Check domain/ has real files (not just .gitkeep)
    domain = knowledge / "domain"
    domain_files = [f for f in domain.iterdir() if f.name != ".gitkeep"] if domain.exists() else []
    results.append(check(
        "knowledge/domain/ has content",
        bool(domain_files),
        "still empty — write domain knowledge as you learn it" if not domain_files else f"{len(domain_files)} file(s)",
        warning=True
    ))

    # Check procedural/ has real files
    procedural = knowledge / "procedural"
    proc_files = [f for f in procedural.iterdir() if f.name != ".gitkeep"] if procedural.exists() else []
    results.append(check(
        "knowledge/procedural/ has content",
        bool(proc_files),
        "still empty — write procedural knowledge as you learn it" if not proc_files else f"{len(proc_files)} file(s)",
        warning=True
    ))

    # Check INDEX.md references real files
    index = knowledge / "INDEX.md"
    if index.exists():
        index_content = index.read_text()
        has_entries = any(
            line.strip().startswith("- [") and "gitkeep" not in line
            for line in index_content.splitlines()
        )
        results.append(check(
            "knowledge/INDEX.md has entries",
            has_entries,
            "INDEX.md has no file entries yet" if not has_entries else "",
            warning=True
        ))

    # Check SESSION.md is not blank — only meaningful after first real session
    # Skip on fresh projects (task.md still has placeholder text)
    task_md = PROJECT_ROOT / "task.md"
    project_is_fresh = task_md.exists() and (
        "[Objective Name]" in task_md.read_text() or "Task 1" in task_md.read_text()
    )
    session = knowledge / "SESSION.md"
    if session.exists() and not project_is_fresh:
        content = session.read_text().strip()
        template_lines = {"# Session Log", "## Current Session", "- **Started**:", "- **Goal**:", "- **Status**:"}
        non_template = [
            l for l in content.splitlines()
            if l.strip() and not any(l.strip().startswith(t) for t in template_lines)
            and not l.startswith("#") and not l.startswith("<!--")
        ]
        results.append(check(
            "knowledge/SESSION.md has session data",
            bool(non_template),
            "still a blank template" if not non_template else "",
            warning=True
        ))

    return results


# ── Task tracking ─────────────────────────────────────────────────────────────

def check_tasks() -> list[bool]:
    section("Task Tracking")
    results = []

    task_md = PROJECT_ROOT / "task.md"
    if not task_md.exists():
        results.append(check("task.md exists", False))
        return results

    content = task_md.read_text()
    is_template = "[Objective Name]" in content or "Task 1" in content
    results.append(check(
        "task.md has been updated from template",
        not is_template,
        "still using placeholder text" if is_template else "",
        warning=True
    ))

    return results


# ── Tests ─────────────────────────────────────────────────────────────────────

def check_tests() -> list[bool]:
    section("Tests")
    results = []

    tests_dir = PROJECT_ROOT / "tests"
    test_files = [f for f in tests_dir.iterdir() if f.suffix == ".py" and f.name != "_template_test.py"] if tests_dir.exists() else []
    results.append(check(
        "Real test files exist",
        bool(test_files),
        "only _template_test.py found — write project tests" if not test_files else f"{len(test_files)} test file(s)",
        warning=True
    ))

    if test_files:
        try:
            result = subprocess.run(
                ["python3", "-m", "pytest", "tests/", "-q", "--tb=short"],
                cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=60
            )
            passed = result.returncode == 0
            summary = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else "no output"
            results.append(check("Tests pass", passed, summary if not passed else ""))
        except subprocess.TimeoutExpired:
            results.append(check("Tests pass", False, "timed out after 60s"))
        except FileNotFoundError:
            results.append(check("pytest available", False, "install: pip install pytest"))

    return results


# ── Execution scripts ─────────────────────────────────────────────────────────

def check_execution() -> list[bool]:
    section("Execution Scripts")
    results = []

    execution_dir = PROJECT_ROOT / "execution"
    real_scripts = [
        f for f in execution_dir.iterdir()
        if f.suffix == ".py" and f.name != "_template.py"
    ] if execution_dir.exists() else []

    results.append(check(
        "Real execution scripts exist",
        bool(real_scripts),
        "only _template.py found" if not real_scripts else f"{len(real_scripts)} script(s)",
        warning=True
    ))

    # Check each script has --dry-run support
    for script in real_scripts:
        content = script.read_text()
        has_dry_run = "--dry-run" in content
        results.append(check(
            f"{script.name} has --dry-run flag",
            has_dry_run,
            "add: parser.add_argument('--dry-run')" if not has_dry_run else "",
            warning=True
        ))

    # ── Coupling Audit: Check if scripts are referenced in directives ──────────
    directives_dir = PROJECT_ROOT / "directives"
    directive_files = list(directives_dir.glob("*.md"))
    all_directive_content = ""
    for df in directive_files:
        all_directive_content += df.read_text()

    for script in real_scripts:
        is_referenced = script.name in all_directive_content
        results.append(check(
            f"{script.name} referenced in directives/",
            is_referenced,
            "add to a directive SOP to ensure 3-layer coupling" if not is_referenced else "",
            warning=True
        ))

    return results


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Project health check")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings too")
    parser.add_argument("--fix", action="store_true", help="Attempt to fix common issues")
    args = parser.parse_args()

    # Pass fix preference to checker functions
    check_env.fix_enabled = args.fix

    print(f"\n{'='*52}")
    print(f"  Health Check: {PROJECT_ROOT.name}")
    print(f"{'='*52}")

    all_results: list[bool] = []
    warning_results: list[bool] = []

    # Run all checks — collect hard failures and warnings separately
    for check_fn in [
        check_required_files,
        check_env,
        check_secrets,
        check_knowledge,
        check_tasks,
        check_tests,
        check_execution,
    ]:
        results = check_fn()
        all_results.extend(results)

    total = len(all_results)
    passed = sum(all_results)
    failed = total - passed

    print(f"\n{'─'*52}")
    print(f"  {passed}/{total} checks passed", end="")
    if failed:
        print(f"  ·  {FAIL} {failed} failed", end="")
    print("\n")

    if failed:
        print("Run 'python3 scripts/health_check.py' after fixing issues.\n")
        sys.exit(1)
    else:
        print("Project looks healthy.\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
