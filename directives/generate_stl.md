# Directive: Generate STL Trinket

## Goal

Generate a geometrically correct, printable STL file for the Bambu Labs A1 Mini
from a plain-text description. Output goes to `.tmp/` for preview and download.

## Inputs

- **Description**: plain-text description of the trinket (CLI arg or from Streamlit UI)
- **Environment variables**: `ANTHROPIC_API_KEY` in `.env`
- **Dependencies**: trimesh, manifold3d, anthropic (see requirements.txt)

## Tools/Scripts

- `execution/generate_stl.py "description"` — primary generator
  - `--output <path>` — override output path (default: `.tmp/<timestamp>_<slug>.stl`)
  - `--dry-run` — print prompt only, no API call or file creation
  - `--retries N` — max generation attempts (default: 3)
- `execution/evaluate.py` — run the Karpathy loop evaluator on a fixed fixture
- `streamlit run src/app.py` — launch the interactive UI

## Outputs

| Artifact | Location | Format | Notes |
|----------|----------|--------|-------|
| Generated STL | `.tmp/<ts>_<slug>.stl` | Binary STL | Gitignored |
| Eval result | stdout JSON | JSON | `{"score", "details", "reasoning"}` |
| Loop results | `results.tsv` | TSV | score, iteration, timestamp |

## Dispatch Interface

From Claude Code (iOS or macOS dispatch), run:

```
python3 execution/generate_stl.py "your trinket description here"
```

The script outputs JSON to stdout. The `path` field contains the STL file location.
To open the STL in the Streamlit app, run `streamlit run src/app.py` and use
the history panel to load the latest generated file.

Shortcut via Makefile:
```
make generate prompt="a cute mushroom"
make app       # launch Streamlit UI
make loop      # run one eval cycle
```

## Acceptance Criteria

The directive is complete when:

- [ ] `generate_stl.py "a cute hedgehog"` exits 0 and produces a `.stl` in `.tmp/`
- [ ] The STL opens in the Streamlit 3D viewer without error
- [ ] `result.is_watertight == True` in the stats JSON
- [ ] Dimensions are within 170×170×170 mm
- [ ] `evaluate.py` produces a score > 0
- [ ] `streamlit run src/app.py` renders without import errors

## Edge Cases

- **Boolean union fails**: trimesh boolean may fail if meshes don't overlap.
  The `result.fix_normals()` + `result.fill_holes()` calls usually recover.
  If not, the next retry sends the error back to Claude for a corrected attempt.

- **Code produces no `result`**: The runner script appends an existence check for
  `result` before exporting — safe failure with clear stderr message.

- **STL is not watertight after booleans**: `fill_holes()` is called automatically.
  If the mesh is still not watertight, it will still be exported but the stats
  will flag `is_watertight: false` and `printable: false`.

- **API rate limit**: anthropic SDK raises `RateLimitError` — surfaces in `error`
  field of JSON output. Retry after a few seconds.

- **Timeout**: Code execution is capped at 60s per attempt. Complex booleans
  (especially with high-poly icospheres) can be slow; keep subdivisions ≤ 4.

## Rollback Plan

All STLs go to `.tmp/` (gitignored). Nothing is mutated in the repo by generation.
To undo a loop run that degraded `prompts.py`, use `git checkout execution/prompts.py`.

## Last Validated

<!-- YYYY-MM-DD — result (✅ passed / ❌ failed) -->

## Learnings

<!-- Append dated learnings here as they are discovered -->
