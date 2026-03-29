#!/usr/bin/env python3
"""
generate_stl.py — Generate a printable STL trinket from a text description.

Uses Claude to generate trimesh Python code, executes it in a sandboxed
subprocess, validates the resulting STL, and writes it to .tmp/.

Usage:
    python3 execution/generate_stl.py "a cute hedgehog curled into a ball"
    python3 execution/generate_stl.py "a small mushroom" --output .tmp/mushroom.stl
    python3 execution/generate_stl.py "a geometric crystal" --dry-run
    python3 execution/generate_stl.py "a star" --retries 5

Outputs JSON to stdout:
    {"success": true, "path": ".tmp/...", "stats": {...}, "code": "..."}
    {"success": false, "error": "...", "code": "..."}
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from dotenv import load_dotenv
import anthropic

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = PROJECT_ROOT / ".tmp"

# Load API key — search project root, then sibling projects, then env
load_dotenv(PROJECT_ROOT / ".env")
if not os.getenv("ANTHROPIC_API_KEY"):
    for _fb in sorted(PROJECT_ROOT.parent.glob("*/.env")):
        load_dotenv(_fb, override=True)
        if os.getenv("ANTHROPIC_API_KEY"):
            break

sys.path.insert(0, str(PROJECT_ROOT / "execution"))
from prompts import build_generation_prompt  # noqa: E402


# ── helpers ──────────────────────────────────────────────────────────────────

def _extract_code(text: str) -> str | None:
    """Pull the first ```python ... ``` block from Claude's response."""
    m = re.search(r"```python\s*\n(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Fallback: plain code (no fences)
    if "import trimesh" in text:
        return text.strip()
    return None


def _run_code(code: str, output_path: Path, timeout: int = 60) -> tuple[bool, str]:
    """
    Execute the generated trimesh code in a subprocess.
    The code must assign its final mesh to `result`; we append the export call.

    Returns (success, stderr_or_empty).
    """
    runner_suffix = f"""

# ── auto-appended by generate_stl.py ─────────────────────────────────────────
import sys as _sys
if "result" not in dir():
    print("ERROR: no variable named 'result' found", file=_sys.stderr)
    _sys.exit(1)
if not hasattr(result, "export"):
    print(f"ERROR: result is not a trimesh.Trimesh (got {{type(result)}})", file=_sys.stderr)
    _sys.exit(1)
result.fix_normals()
if not result.is_watertight:
    result.fill_holes()
result.export("{output_path}")
print(f"EXPORTED: {{len(result.faces)}} faces → {output_path}")
"""
    full_code = code + runner_suffix

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", prefix="stl_gen_", delete=False
    ) as f:
        f.write(full_code)
        tmp_py = f.name

    try:
        proc = subprocess.run(
            [sys.executable, tmp_py],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if proc.returncode != 0:
            return False, proc.stderr.strip() or proc.stdout.strip()
        return True, ""
    except subprocess.TimeoutExpired:
        return False, f"Execution timed out after {timeout}s"
    finally:
        Path(tmp_py).unlink(missing_ok=True)


def _validate_stl(path: Path) -> dict:
    """Load STL with trimesh and return stats dict."""
    try:
        import trimesh  # noqa: PLC0415
        mesh = trimesh.load(str(path), force="mesh")
        bounds = mesh.bounds  # [[minX,minY,minZ],[maxX,maxY,maxZ]]
        size = (bounds[1] - bounds[0]).tolist()
        within_volume = all(s <= 170 for s in size)
        min_dim = min(size)
        return {
            "faces": int(len(mesh.faces)),
            "vertices": int(len(mesh.vertices)),
            "is_watertight": bool(mesh.is_watertight),
            "volume_mm3": round(float(mesh.volume), 2),
            "size_mm": [round(s, 2) for s in size],
            "within_build_volume": within_volume,
            "min_dim_ok": min_dim >= 5.0,
            "printable": bool(mesh.is_watertight and within_volume and min_dim >= 5.0),
        }
    except Exception as exc:
        return {"error": str(exc), "printable": False}


def _slug(description: str) -> str:
    """Turn a description into a filename-safe slug."""
    return re.sub(r"[^a-z0-9]+", "_", description.lower())[:40].strip("_")


# ── main ─────────────────────────────────────────────────────────────────────

def generate(
    description: str,
    output_path: Path | None = None,
    dry_run: bool = False,
    max_retries: int = 3,
) -> dict:
    """
    Generate an STL for the given description.
    Returns a result dict (same shape as stdout JSON).
    """
    TMP_DIR.mkdir(exist_ok=True)

    if output_path is None:
        ts = int(time.time())
        output_path = TMP_DIR / f"{ts}_{_slug(description)}.stl"

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    last_error: str = ""
    code: str = ""

    for attempt in range(1, max_retries + 1):
        # Build prompt — include previous error for retry
        prompt = build_generation_prompt(description)
        if last_error and attempt > 1:
            prompt += (
                f"\n\nPREVIOUS ATTEMPT FAILED with this error:\n```\n{last_error}\n```"
                "\nFix the issue and try again. Pay attention to the error message."
            )

        if dry_run:
            return {"success": True, "dry_run": True, "prompt": prompt}

        # Call Claude
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text

        code = _extract_code(raw)
        if not code:
            last_error = "Claude did not return a Python code block"
            continue

        # Execute
        success, err = _run_code(code, output_path)
        if not success:
            last_error = err
            continue

        # Validate
        if not output_path.exists():
            last_error = "Code ran but no STL file was produced"
            continue

        stats = _validate_stl(output_path)
        return {
            "success": True,
            "path": str(output_path),
            "description": description,
            "attempt": attempt,
            "stats": stats,
            "code": code,
        }

    return {
        "success": False,
        "error": last_error,
        "description": description,
        "code": code,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a printable STL trinket")
    parser.add_argument("description", help="What to generate, e.g. 'a cute mushroom'")
    parser.add_argument("--output", "-o", help="Output .stl path (default: .tmp/)")
    parser.add_argument("--dry-run", action="store_true", help="Print prompt only, no API call")
    parser.add_argument("--retries", type=int, default=3, help="Max generation attempts")
    args = parser.parse_args()

    output = Path(args.output) if args.output else None
    result = generate(
        description=args.description,
        output_path=output,
        dry_run=args.dry_run,
        max_retries=args.retries,
    )
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
