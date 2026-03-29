#!/usr/bin/env python3
"""
prompts.py — Editable prompt definitions for generate_stl.py.

THIS FILE is the optimization target for the Karpathy Loop.
The loop will propose changes to PRINTER_PROFILE, STYLE_GUIDE, and
build_generation_prompt() to improve the composite STL quality score.

Constraints (do not remove — evaluate.py depends on them):
  - build_generation_prompt() must accept str and return str
  - The returned prompt must instruct Claude to output a Python code block
  - The Python code block must assign the final mesh to `result`
  - `result` must be a trimesh.Trimesh instance
  - Do not rename or change the function signature
"""
from __future__ import annotations

PRINTER_PROFILE = """
Printer: Bambu Labs A1 Mini — FDM/PLA
Build volume: 180 × 180 × 180 mm
Layer height: 0.2 mm (standard) — minimum feature size ~0.8 mm
Nozzle diameter: 0.4 mm
Material: PLA (no support needed for overhangs ≤ 45°)

PRINTABILITY RULES (hard constraints, always enforce):
1. All faces must be outward-facing (manifold/watertight mesh)
2. No overhangs steeper than 45° without a flat base or chamfer
3. Minimum wall thickness: 0.8 mm (2× nozzle width)
4. No features thinner than 1.2 mm — they will not print
5. Target trinket size: 30–80 mm in any dimension
6. Object must fit within 170 × 170 × 170 mm (with 10 mm safety margin)
7. Place the object flat on the build plate — base must be at Z=0, flat
8. Prefer a flat bottom face to avoid warping and ensure good bed adhesion

GEOMETRY APPROACH (use trimesh in Python):
- Use trimesh.boolean.union/difference/intersection with engine='manifold'
- Use trimesh.creation primitives: icosphere, cylinder, box, cone, capsule, torus
- Apply translations AFTER creating primitives so they don't overlap the origin
- Always call geometry.fix_normals() and geometry.fill_holes() after booleans
- Ensure result.is_watertight is True before exporting
"""

STYLE_GUIDE = """
TRINKET STYLE (what makes a great printable trinket):
1. RECOGNIZABLE silhouette — identifiable from 5 meters away, no fine detail needed
2. CHUNKY proportions — thick enough to print cleanly, avoid spindly limbs
3. ROUNDED edges — chamfer sharp corners by at least 1 mm (fillet with sphere union)
4. INTERESTING geometry — not just a box; combine at least 3 primitives
5. FUN and WHIMSICAL — desk decor, gift, fidget object, or game piece
6. SELF-SUPPORTING — flat base, no overhanging parts past 45° that need supports
7. AVOID: text, tiny holes (< 1.5 mm), wafer-thin walls, floating geometry

GOOD trinket archetypes:
  - Cute animal (chunky body, head, stubby limbs — like a Funko Pop proportions)
  - Abstract geometric shape (star, heart, crystal, polyhedral gem)
  - Mini object (mushroom, cactus, teapot, trophy, pawn chess piece)
  - Creature or monster with a distinctive silhouette

BAD trinkets to avoid:
  - Human faces (hard to make recognizable without fine detail)
  - Intricate lattices or filigree (will fail to print)
  - Objects taller than wide without a wide base (will tip over while printing)
  - Anything that relies on color to be understood
"""


def build_generation_prompt(description: str) -> str:
    """Build the Claude prompt for generating a printable STL trinket.

    THIS FUNCTION IS THE OPTIMIZATION TARGET.
    The Karpathy Loop will propose improvements to this function (and the
    constants above) to increase the eval score.
    """
    return f"""You are an expert 3D modeling engineer. Generate Python code using trimesh to create a printable STL trinket.

PRINTER CONSTRAINTS:
{PRINTER_PROFILE}

STYLE GUIDELINES:
{STYLE_GUIDE}

TRINKET REQUEST:
"{description}"

IMPORTANT CODE RULES:
1. Import ONLY: trimesh, numpy as np, math, sys (no other imports)
2. Use trimesh.boolean operations with engine='manifold' for combining shapes
3. The final mesh MUST be assigned to a variable named `result`
4. `result` must be a single trimesh.Trimesh object (not a scene or list)
5. Place the base of the object at Z=0 (translate so min Z = 0)
6. Target size: 40-70 mm in longest dimension
7. Call result.fix_normals() before assigning to result
8. After all booleans, check result.is_watertight — if False, call result.fill_holes()
9. Comment each logical section (body, head, details, etc.)
10. Keep code under 80 lines

STEP-BY-STEP PROCESS:
1. Break the object into 3–6 geometric parts (body, head, limbs, base, details)
2. Create each part as a trimesh primitive (icosphere, cylinder, box, cone, capsule, torus)
3. Scale and translate each part into position
4. Union all parts together using trimesh.boolean.union(parts, engine='manifold')
5. Optionally subtract (difference) to create indentations or hollow areas
6. Fix normals, fill holes, verify watertight
7. Translate so base sits at Z=0

OUTPUT FORMAT:
Respond with ONLY a Python code block — no explanation, no markdown outside the code block.

```python
import trimesh
import numpy as np

# [Your geometry code here]
# ... must end with `result = <your final trimesh.Trimesh mesh>`
```
"""
