# Directive: Project Bootstrap

> Execute this directive when a user shares a new project vision for the first time.
> Goal: populate the project's knowledge and planning files *before* writing any code.

## Goal

Transform a user's natural-language project vision into a fully populated project scaffold —
so every subsequent session starts with accurate context instead of re-deriving it from conversation.

## Inputs

- User's project description (verbal or written — any level of detail)
- This template's existing stub files

## Steps

Work through these in order. Each step has an acceptance criterion.

### 1. Populate `knowledge/domain/project.md`

Fill in every table field from the user's description. For anything not mentioned:
- Infer a reasonable default and mark it `<!-- assumed -->`
- Leave genuinely unknown fields as `<!-- TBD — ask user -->`

Do not leave the template placeholder comments unchanged.

**Done when:** file has no unreplaced `<!-- ... -->` placeholders except genuine unknowns.

---

### 2. Populate `knowledge/context.md`

Update these fields specifically:
- `Name`, `Purpose`, `Deploy`
- `Stack Context` — language, framework, key deps, data sources, external APIs
- `Known Constraints` — anything the user flagged (rate limits, budgets, data freshness, etc.)
- `Out of Scope` — what they explicitly said this won't do, or what you inferred from scope

Do not edit the root `AGENTS.md` — that file contains architecture instructions, not project context.

**Done when:** no blank fields remain in the Project and Stack Context sections of `knowledge/context.md`.

---

### 3. Populate `README.md`

- Replace `[Project Name]` with the real name
- Write a one-sentence description
- Update the Architecture section if the stack differs from the template defaults

**Done when:** README has no `[Project Name]` placeholder and describes the actual project.

---

### 4. Draft directives for each major workflow

For each distinct workflow the user described:
1. Copy `directives/_template.md` → `directives/[verb_noun].md`
2. Fill in: Goal, Inputs, expected Outputs
3. Leave Acceptance Criteria, Edge Cases, and Rollback as stubs — they get filled as the work proceeds

Name directives by verb+noun in snake_case:
- `fetch_data.md`, `process_records.md`, `generate_report.md`, `sync_calendar.md`

**Done when:** one directive file exists per major workflow. Minimum 1.

---

### 5. Update `task.md`

- Set `## Objective` to the first concrete milestone (not the full vision)
- List 3–5 steps toward that milestone
- Add a progress log entry: `YYYY-MM-DD HH:MM — Bootstrap complete`

**Done when:** task.md contains a real objective and at least one step.

---

### 6. Update `knowledge/INDEX.md`

Add a row for every new file created or meaningfully updated during bootstrap.
Update the `Last Updated` column with today's date.

**Done when:** INDEX.md reflects the current state of `knowledge/`.

---

### 6.5 Seed Claude project memory

Populate `.claude/memory/project_context.md` with a condensed version of the project context.
This file is symlinked to `~/.claude/projects/[encoded]/memory/` by `init-repo.sh`, so it
auto-loads at the start of every session without the agent having to be told to read it.

Copy the following from what you just wrote in `knowledge/context.md`:
- Name, Purpose, Deploy
- Stack (brief — language, framework, key deps only)
- **Known Constraints verbatim** — these are the highest-signal facts for future sessions
- **Out of Scope verbatim** — prevents scope drift during long runs

Also update `.claude/memory/MEMORY.md` — replace `[Project Name]` in the heading with the real name.

**Done when:** `.claude/memory/project_context.md` has no `[placeholder]` values and
`.claude/memory/MEMORY.md` heading shows the real project name.

---

### 7. Confirm with the user

Present a summary:

```
## Bootstrap Summary

**Project:** [name]
**Purpose:** [one sentence]
**Stack:** [brief]
**Workflows drafted:** [list directive filenames]
**First milestone:** [from task.md]

**Assumptions I made:**
- [assumption 1]
- [assumption 2]

**One question before I start coding:**
[Most important ambiguity — if any. If none, say so.]
```

Wait for confirmation or corrections before writing any code.

---

## Outputs

| Artifact | Location |
|----------|----------|
| Project identity | `knowledge/domain/project.md` |
| Agent context | `knowledge/context.md` |
| **Claude auto-memory** | `.claude/memory/project_context.md` (auto-loads every session) |
| Human-facing docs | `README.md` |
| Workflow SOPs | `directives/[workflow].md` (one per major workflow) |
| Active task | `task.md` |
| Knowledge index | `knowledge/INDEX.md` |

## Edge Cases

- **Vague vision**: fill what you can, mark unknowns `<!-- TBD -->`, ask one question at step 7
- **Very large vision**: identify the 3 most important workflows and draft those; note the rest as "future directives" in task.md
- **Vision changes mid-bootstrap**: finish the current pass, then revise — don't restart

## Rollback Plan

Bootstrap only writes Markdown files. Nothing is irreversible. If the user wants to restart, delete the populated files and re-run from the template stubs.

## Last Validated

<!-- YYYY-MM-DD — result -->

## Learnings

<!-- Append dated learnings here -->
