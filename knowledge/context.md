# Project Context — [Project Name]

> This file is populated during project bootstrap from the user's vision description.
> It is read at the start of every session to restore project context.
> Update it when decisions change — not just when they are first made.
> For architecture and design history, see DECISIONS.md.

## Project

- **Name**: STL Trinket Creator
- **Purpose**: Generate 3D-printable STL trinkets from natural-language descriptions using Claude + trimesh. Includes a Streamlit UI with Three.js 3D preview, Karpathy loop for prompt optimization, and a CLI dispatch interface.
- **Deploy**: Local (Streamlit). Run `streamlit run src/app.py` or `make app`.

## Stack Context

- **Language(s)**: Python 3.12+
- **Framework(s)**: Streamlit (UI), trimesh + manifold3d (geometry), Three.js r128 (in-browser STL preview via st.components.v1.html)
- **Key dependencies**: anthropic, streamlit, trimesh, manifold3d, numpy
- **Data sources**: User text descriptions (free-form) + fixed eval fixture in tests/fixtures/trinket_prompt.json
- **External services/APIs**: Anthropic Claude API (claude-sonnet-4-6 for generation, claude-haiku for eval scoring)
- **Environment**: ANTHROPIC_API_KEY in .env

## Conventions

- Generated STLs go to `.tmp/` (gitignored) — never committed
- Karpathy loop optimization target: `execution/prompts.py` (do not touch `execution/evaluate.py`)
- Generated Python code uses `result` as the final mesh variable name — hardcoded in the runner
- trimesh boolean operations require `engine='manifold'` (needs manifold3d pip package)
- STL dimensions in millimeters throughout

## Key Decisions

- **trimesh over OpenSCAD**: Chose pure Python (trimesh+manifold3d) over OpenSCAD CLI to avoid external binary dependency. Means LLM generates Python code, not SCAD.
- **subprocess execution of LLM code**: Generated trimesh code runs in a sandboxed subprocess with 60s timeout. Runner appends the export call — generated code never touches the filesystem.
- **Three.js r128 CDN (non-module)**: Used r128 (last CommonJS release) for simplicity in `st.components.v1.html()` — avoids ES module complications in iframes.
- **Haiku for fun-factor scoring**: Separate scorer profile in evaluate.py (deliberately different wording from prompts.py) prevents the loop from gaming the eval.

## Known Constraints

- trimesh boolean union fails if meshes have no overlap — generate_stl.py retries with error message
- manifold3d boolean ops can be slow on high-poly meshes; keep icosphere subdivisions ≤ 4
- Streamlit re-renders entire page on state change — 3D viewer loses position; this is acceptable
- Claude code generation may produce non-manifold geometry; fill_holes() is always called but may not fully fix complex topology errors

## Out of Scope

- Text-embossed STLs (user explicitly excluded)
- Multi-part / multi-color prints
- Supports or rafts generation
- Slicer integration (Bambu Studio)
- Cloud deployment / sharing

## Learning System

All knowledge files are written to `knowledge/` at this project root.

On every session start:
- Read `knowledge/INDEX.md`
- Read `knowledge/context.md` (this file) for project context
- Read `knowledge/SESSION.md` if present and resume from last known checkpoint
- Flag any stale or conflicting knowledge entries before proceeding
