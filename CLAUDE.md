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

1. **Enforce Project Template:** Instantly ensure the new project initializes and strictly follows the architecture and files defined in `/Users/danielbally/Git/project-template`. Copy the template files to the new folder before proceeding.
2. **Populate `knowledge/domain/project.md`** — fill in name, purpose, owner, stack, external APIs, data sources, known constraints from what the user described. Infer reasonable defaults; flag anything unclear.
3. **Populate `README.md`** — project name, one-line description, architecture notes specific to this project.
4. **Populate `knowledge/context.md`** — update Name, Purpose, Deploy, Stack Context, Known Constraints, and Out of Scope from the vision. This is the per-session context file; make it accurate. Do not edit the root `AGENTS.md` — that file contains architecture instructions.
5. **Draft directives** — for each major workflow the user described, create `directives/[workflow].md` from `directives/_template.md`. Name them by verb+noun: `fetch_data.md`, `generate_report.md`, `sync_calendar.md`.
6. **Update `task.md`** — set the objective to the first milestone, list the first 3–5 steps.
7. **Update `knowledge/INDEX.md`** — add rows for any new knowledge files created.
8. **Confirm with the user** — summarize what you populated and what assumptions you made. Ask one clarifying question if anything material is ambiguous. Only then proceed to implementation.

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

These are not optional. They are tied to specific actions — not vague feelings of "having learned something."

**During the session — use SESSION.md as a running log (low friction):**
- Open `knowledge/SESSION.md` at the start of every session and fill in Goal and Status
- After every significant action (bug fixed, feature added, package changed, file archived) → append a checkpoint line to SESSION.md
- When an error occurs → log it to `knowledge/ERRORS.md` immediately, before the next action. Do not batch errors.

**Concrete write triggers (these actions always require a knowledge write):**

| Action taken | What to write |
|---|---|
| Fixed a bug | `knowledge/ERRORS.md` — error, cause, fix, graduated-to |
| Installed / changed a dependency | `knowledge/domain/deps.md` — version, why pinned, gotchas |
| Completed a feature or task | `knowledge/procedural/` — what worked, command used |
| Learned an API constraint or quirk | `knowledge/domain/` — the constraint and where it applies |
| Made an architecture decision | `knowledge/DECISIONS.md` — decision, alternatives considered, reason |
| Added a new knowledge file | `knowledge/INDEX.md` — new row with file, type, date, summary |

**At session end — promote SESSION.md to permanent knowledge:**
1. Read SESSION.md checkpoints
2. For each checkpoint: does the relevant `domain/` or `procedural/` file reflect it? If not, write it now.
3. Update `knowledge/INDEX.md` Last Updated dates
4. Clear SESSION.md checkpoints — leave only Last Known State filled in for next session

**If `knowledge/` doesn't exist in a project being edited:** create it from project-template before making any other changes.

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
