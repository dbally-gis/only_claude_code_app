#!/usr/bin/env python3
"""
evaluate.py — Immutable eval harness for the STL Trinket Karpathy Loop.

⚠️  DO NOT MODIFY: this file defines the metric.
    The loop edits execution/prompts.py only — not this file.

What it does:
  1. Loads the fixed trinket prompt from tests/fixtures/trinket_prompt.json
  2. Calls generate_stl.generate() (which imports the current prompts.py under test)
  3. Validates the resulting STL for printability: manifold, build volume, size
  4. Asks Claude Haiku to score the geometry for "fun trinket" quality (0–30)
  5. Computes composite score: execution (0–40) + printability (0–30) + fun (0–30)

Stdout: JSON {"score": float, "details": {...}, "reasoning": str}
Exit 0 on success, non-zero on crash (loop treats non-zero as score=0).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
import anthropic

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURE = PROJECT_ROOT / "tests" / "fixtures" / "trinket_prompt.json"

load_dotenv(PROJECT_ROOT / ".env")
if not os.getenv("ANTHROPIC_API_KEY"):
    for _fb in sorted(PROJECT_ROOT.parent.glob("*/.env")):
        load_dotenv(_fb, override=True)
        if os.getenv("ANTHROPIC_API_KEY"):
            break

# ── Scorer profile — deliberately separate from prompts.py so the loop cannot
#    game the eval by echoing the exact words used here. ──────────────────────
_SCORER_PROFILE = """
A great fun trinket for a 3D printer is:
  - RECOGNIZABLE: identifiable without colour, from a single still image
  - CHUNKY: thick walls and limbs, no fragile thin features
  - INTERESTING: more than one shape combined; has personality
  - SELF-SUPPORTING: flat base, no overhangs that need supports
  - APPROPRIATELY SIZED: 30–80 mm in longest dimension

Score each criterion 0–10, then weight:
  - Recognizability: ×1.2
  - Chunkiness / printability: ×1.0
  - Visual interest: ×0.8
  - Sum the three weighted scores, then normalise to 0–30.
  - Bonus +5 if it could plausibly be sold as a cute desk trinket
  - Penalty –5 if you spot obvious printability issues (thin walls, spindly parts)
  - Clamp to [0, 30]
"""


def _score_fun(client: anthropic.Anthropic, description: str, stats: dict) -> tuple[float, str]:
    """Ask Claude Haiku to score the generated STL for 'fun trinket' quality."""
    size = stats.get("size_mm", [0, 0, 0])
    size_str = f"{size[0]:.1f} × {size[1]:.1f} × {size[2]:.1f} mm"
    faces = stats.get("faces", 0)
    watertight = stats.get("is_watertight", False)

    prompt = f"""You are evaluating the quality of a programmatically generated 3D trinket for a desktop FDM printer.

USER'S REQUEST: "{description}"

GEOMETRY STATS:
  - Dimensions: {size_str}
  - Faces: {faces}
  - Watertight: {watertight}
  - Printable (passes all checks): {stats.get("printable", False)}

EVALUATION CRITERIA:
{_SCORER_PROFILE}

Respond with ONLY this JSON (no markdown, no extra text):
{{
  "recognizability": int,
  "chunkiness": int,
  "visual_interest": int,
  "bonus": int,
  "penalty": int,
  "fun_score": float,
  "reasoning": "1-2 sentences on what's good and what's lacking"
}}
"""
    r = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    text = r.content[0].text.strip()
    text = re.sub(r"^```(?:json)?\n?", "", text)
    text = re.sub(r"\n?```$", "", text).strip()
    data = json.loads(text)
    return float(data["fun_score"]), data["reasoning"]


def main() -> None:
    if not FIXTURE.exists():
        print(json.dumps({
            "score": 0.0,
            "details": {},
            "reasoning": f"Fixture not found: {FIXTURE}",
        }))
        sys.exit(1)

    fixture = json.loads(FIXTURE.read_text())
    description = fixture["prompt"]

    # Reload generate module fresh so it picks up current prompts.py
    exec_dir = str(PROJECT_ROOT / "execution")
    if exec_dir not in sys.path:
        sys.path.insert(0, exec_dir)
    for mod in list(sys.modules.keys()):
        if mod in ("prompts", "generate_stl"):
            del sys.modules[mod]

    try:
        import generate_stl as gs  # noqa: PLC0415
    except Exception as exc:
        print(json.dumps({
            "score": 0.0,
            "details": {},
            "reasoning": f"Import error (likely bad prompts.py): {exc}",
        }))
        sys.exit(1)

    # ── Run generation ────────────────────────────────────────────────────────
    try:
        result = gs.generate(description, max_retries=2)
    except Exception as exc:
        print(json.dumps({
            "score": 0.0,
            "details": {},
            "reasoning": f"generate() raised: {exc}",
        }))
        sys.exit(1)

    # ── Score: execution (0–40) ───────────────────────────────────────────────
    if not result["success"]:
        print(json.dumps({
            "score": 0.0,
            "details": {"generation_error": result.get("error")},
            "reasoning": f"Generation failed: {result.get('error')}",
        }))
        sys.exit(0)

    execution_score = 40.0  # Code ran and produced an STL

    # ── Score: printability (0–30) ────────────────────────────────────────────
    stats = result.get("stats", {})
    printability_score = 0.0
    if stats.get("is_watertight"):
        printability_score += 15.0
    if stats.get("within_build_volume"):
        printability_score += 8.0
    if stats.get("min_dim_ok"):
        printability_score += 7.0

    # ── Score: fun factor (0–30) via Haiku ───────────────────────────────────
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    try:
        fun_score, reasoning = _score_fun(client, description, stats)
    except Exception as exc:
        fun_score = 0.0
        reasoning = f"Haiku scorer failed: {exc}"

    total = round(execution_score + printability_score + fun_score, 2)

    print(json.dumps({
        "score": total,
        "details": {
            "execution_score": execution_score,
            "printability_score": printability_score,
            "fun_score": fun_score,
            "stats": stats,
            "attempts": result.get("attempt", 1),
        },
        "reasoning": reasoning,
    }))


if __name__ == "__main__":
    main()
