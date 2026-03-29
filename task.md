# Task: Project Scaffold & First Feature Direction

## Objective

Set up the only_claude_code_app project scaffold and establish the first feature direction.

## Context

New project bootstrapped from project-template. Purpose not yet defined — milestone 1 establishes intent, structure, and direction before any code is written.

## Acceptance Criteria

- [ ] App purpose documented in `knowledge/domain/project.md`
- [ ] First directive drafted in `directives/`
- [ ] First execution script stubbed in `execution/`
- [ ] `.env.example` created with any needed keys
- [ ] Health check passes (script runs without error)

## Steps

- [ ] 1. Define app purpose — write `knowledge/domain/project.md` with name, purpose, stack, constraints, and any external APIs
- [ ] 2. Draft first directive — create `directives/[first_workflow].md` from `directives/_template.md` describing the primary workflow
- [ ] 3. Write first execution script — stub `execution/[script].py` with type hints, logging, and a `--dry-run` flag
- [ ] 4. Set up `.env.example` — list all keys the app will need (API keys, tokens, config vars); no real values
- [ ] 5. Run health check — execute the script with `--dry-run` and confirm it exits cleanly; log result here

## Progress Log

### 2026-03-27 — Milestone 1 initialized
- task.md updated with first milestone: scaffold + feature direction.
- Next: define app purpose in knowledge/domain/project.md
