---
editable: execution/prompts.py
eval: python3 execution/evaluate.py
higher_is_better: true
max_iter: 40
eval_timeout: 180
---

# STL Trinket Generator: Optimize for Printability and Fun Factor

## Goal

Improve the composite quality score (0–100) of generated STL trinkets.
The score is assigned by a deterministic printability check (0–70) plus Claude
Haiku evaluating "fun trinket" quality (0–30).

## What You May Change

Rewrite `execution/prompts.py` freely — specifically these three things:

1. **`PRINTER_PROFILE`** — how the printer constraints are described to the generation model
2. **`STYLE_GUIDE`** — what makes a good trinket, archetypes, anti-patterns
3. **`build_generation_prompt()`** — the full prompt body: tone, rules, examples, chain-of-thought

## Hard Constraints (do not violate)

- `build_generation_prompt(description: str) -> str` — signature must stay identical
- The returned prompt **must** instruct Claude to output a ```python ... ``` code block
- The code block **must** assign the final mesh to a variable named `result`
- `result` must be a `trimesh.Trimesh` instance
- Do not add imports that aren't in the allowed set: `trimesh`, `numpy`, `math`, `sys`
- Do not make the prompt shorter than 150 words — quality degrades

## Scoring Breakdown

| Component | Max | What earns it |
|---|---|---|
| Code execution | 40 | Generated Python runs without error |
| Watertight mesh | 15 | `result.is_watertight == True` |
| Fits build volume | 8 | All dims ≤ 170 mm |
| Min dimension OK | 7 | Smallest dim ≥ 5 mm |
| Fun factor (Haiku) | 30 | Recognizable, chunky, interesting, desk-worthy |
| **Total** | **100** | |

## Optimization Directions (try roughly in order)

1. **Stronger geometry instructions**: Be more explicit about which trimesh primitives
   to use for specific shapes (e.g. "use icosphere for round heads, cylinder for stems").

2. **Add worked examples**: Show 2–3 concrete examples of good trimesh code for simple
   trinkets (mushroom, star, hedgehog) so the model has a code template to follow.

3. **Chain-of-thought before code**: Ask the model to plan the geometry in 3–5 bullet
   points before writing any code — forces it to think about decomposition.

4. **Anti-pattern list**: Explicitly name common failure modes (boolean union on meshes
   with no overlap, icosphere too small to boolean-subtract from, etc.).

5. **Printability checklist**: Ask the model to include a comment block at the top
   verifying each printability rule before proceeding.

6. **Size enforcement**: Add explicit instruction to check bounding box in the code
   itself and scale down if > 80 mm.

7. **Boolean error handling**: Instruct the model to catch boolean exceptions and
   fall back to a simpler union if the operation fails.

## What NOT to Explore

- Changing evaluate.py or the fixture (defines the metric — immutable)
- Removing `result` as the variable name
- Using imports other than trimesh/numpy/math/sys

## Current Best Score

See results.tsv — updated automatically each run.
