---
type: domain
last_updated: 2026-03-27
---

# Project Identity

## Overview

| Field | Value |
|-------|-------|
| **Name** | only_claude_code_app |
| **Purpose** | An application built exclusively using Claude Code as the AI coding assistant — demonstrating what Claude Code can build end-to-end |
| **Owner** | Daniel Bally |
| **Status** | active |

## Deploy Target

| Field | Value |
|-------|-------|
| **Environment** | TBD |
| **Platform** | TBD |
| **URL** | TBD |

## Stack

| Layer | Technology |
|-------|-----------|
| Language | TBD (Python 3.11+ or TypeScript) |
| Framework | TBD (Streamlit or React 19 + Vite) |
| Database | TBD |
| Storage | TBD |

## External Dependencies

| Service | Purpose | Auth Method |
|---------|---------|-------------|
| TBD | TBD | TBD |

## Data Sources

TBD — to be defined as the application purpose is scoped.

## Architecture

3-layer architecture:
- **Layer 1 — Directives** (`directives/`): Markdown SOPs defining goals, inputs, tools, outputs, edge cases
- **Layer 2 — Orchestration** (LLM): Read directives → call execution scripts → handle errors → update directives with learnings
- **Layer 3 — Execution** (`execution/`): Deterministic Python scripts with error handling, logging, type hints

Branch: `first_update`

## Known Constraints

- Follows `project-template` conventions exactly — see `/Users/danielbally/Git/project-template`
- Stack is TBD; choose Python/Streamlit or React 19 + TypeScript + Vite depending on UI complexity
- All secrets in `.env` via `python-dotenv` — never hardcoded
- Temp outputs in `.tmp/` — never committed

## Out of Scope

- No multi-agent orchestration beyond the 3-layer pattern
- No direct database writes outside of execution scripts
