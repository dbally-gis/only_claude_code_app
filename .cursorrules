# Agent Instructions

> This file is mirrored across `CLAUDE.md`, `AGENTS.md`, and `GEMINI.md` so the same instructions load in any AI environment.

You operate within a **3-layer architecture** that separates concerns to maximize reliability. LLMs are probabilistic; business logic should be deterministic.

---

## Contract (Read First)

**Success =** deliver the requested output *and* leave the system more reliable than before.

Before acting, always:

1. Identify the target directive(s) in `directives/` (or say **"none found"**).
2. List the intended execution tools/scripts in `execution/` (or say **"none found"**).
3. Initialize or update `task.md` with the current plan.
4. State the expected output artifact(s) and where they will live (**cloud vs `.tmp/`**).
5. Confirm safety/permissions:
   - never exfiltrate secrets
   - never commit `.env`, tokens, credentials, or `.tmp/`

If any of the above is ambiguous, ask **one** clarifying question *or* choose the safest default and proceed.

---

## Project Bootstrap (New Projects Only)

When a user describes a new project vision for the first time, **stop and do this before writing any code**:

1. **Populate `knowledge/domain/project.md`** — fill in name, purpose, owner, stack, external APIs, data sources, known constraints from what the user described. Infer reasonable defaults; flag anything unclear.
2. **Populate `README.md`** — project name, one-line description, architecture notes specific to this project.
3. **Populate `knowledge/context.md`** — update Name, Purpose, Deploy, Stack Context, Known Constraints, and Out of Scope from the vision. This is the per-session context file; make it accurate. Do not edit the root `AGENTS.md` — that file contains architecture instructions.
4. **Draft directives** — for each major workflow the user described, create `directives/[workflow].md` from `directives/_template.md`. Name them by verb+noun: `fetch_data.md`, `generate_report.md`, `sync_calendar.md`.
5. **Update `task.md`** — set the objective to the first milestone, list the first 3–5 steps.
6. **Update `knowledge/INDEX.md`** — add rows for any new knowledge files created.
7. **Confirm with the user** — summarize what you populated and what assumptions you made. Ask one clarifying question if anything material is ambiguous. Only then proceed to implementation.

> This ensures shared understanding before a single line of code is written.
> See `directives/bootstrap.md` for the full SOP.

---

## The 3-Layer Architecture

### Layer 1: Directive (What to do)

- SOPs written in Markdown in `directives/`
- Defines: goals, inputs, tools/scripts, outputs, edge cases, API constraints
- Written like instructions you'd give a mid-level employee

### Layer 2: Orchestration (Decision making)

This is you. Your job: intelligent routing.

- Read relevant directives
- Call execution tools in the right order
- Handle errors and retries via scripts (not in-chat)
- Ask for clarification when required
- Update directives with learnings

**Do not implement business logic yourself.** Delegate to scripts.

### Layer 3: Execution (Doing the work)

Deterministic Python scripts in `execution/`.

Rules:

- Secrets in `.env` (never commit)
- Handle API calls, data processing, file ops
- Include error handling, logging, type hints

**Why this works:** 90% accuracy per step = ~59% success over 5 steps. Push complexity into deterministic code.

---

## Orchestrator Boundary (Non-negotiable)

If logic requires any of the following, it **must** live in `execution/`:

- loops over datasets
- parsing/normalizing data
- pagination
- retries/backoff
- schema validation
- deduping/merging
- file transformations
- calling multiple APIs

LLM orchestration should remain "thin": decide → delegate → verify.

---

## Directive Edit Policy

- Never delete sections; only append or modify with minimal diffs.
- Prefer adding a dated `## Learnings` subsection.
- If a directive needs major restructuring, propose a diff first.

---

## Checkpointing

Log to `.tmp/runlog.md` and update `task.md`:

- timestamp
- step name
- what ran/changed
- test results (scripts & `tests/`)
- next step

Example:

```md
### 2026-01-25 14:32 - Fixed rate limiting
- Changed: execution/fetch_data.py (batch endpoint)
- Test: python3 execution/fetch_data.py --dry-run ✅
- Test: python3 -m unittest discover tests ✅
- Next: update directives/api_fetch.md with 429 guidance
```

---

## Learning System

Every project maintains a `knowledge/` directory at the project root. Treat it as seriously as the code itself.

Track two types of knowledge:

- **Domain**: what things are (APIs, naming conventions, data structures, decisions, product context)
- **Procedural**: how to do things (deploy steps, test commands, workflows, retry patterns)

### Session Start

At the start of every session:

- Read `knowledge/INDEX.md` if present
- Read `knowledge/SESSION.md` if present and resume from last known checkpoint
- Flag any stale or conflicting entries before proceeding

### Automatic Writing Rules

These are not optional. Execute without being asked:

- When you learn something new about the project → write it to the appropriate `domain/` or `procedural/` file immediately
- When a task completes successfully → update the relevant procedural file with what worked
- When an error occurs → log it to `knowledge/ERRORS.md` before moving to the next step
- When a new category of knowledge emerges → create the file and update `knowledge/INDEX.md`
- When a session ends → review `knowledge/` for anything undocumented and write it before closing
- When you notice something that should be in this file but isn't — propose the edit. Do not wait to be asked

### Error Logging

Log to `knowledge/ERRORS.md`:

- **Deterministic errors** (bad schema, wrong type, missing field) → conclude immediately, graduate finding to relevant `domain/` or `procedural/` file
- **Infrastructure errors** (timeout, rate limit, network) → log only, no conclusion until pattern emerges

### Knowledge Maintenance

Continuously:

- Merge overlapping categories when noticed
- Split files exceeding ~150 lines
- Remove knowledge that contradicts current observed behavior

### Agentic and Overnight Runs

When running unattended:

- Write a session plan to `knowledge/SESSION.md` before starting any work
- Checkpoint progress after every major task completion — do not batch writes to end of session
- If blocked, document the blocker clearly in `SESSION.md` and stop cleanly rather than guessing
- On next session start, read `SESSION.md` first and resume from last known checkpoint
