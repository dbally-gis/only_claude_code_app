# Global Conventions

> This file is a pointer only — do not duplicate global rules here.
>
> Global Claude Code conventions for all projects live in:
> - `~/.claude/CLAUDE.md` — user-level config (always loaded)
> - `/Users/danielbally/Git/CLAUDE.md` — workspace-level config (loaded for all Git projects)
>
> Project-specific context for this project lives in:
> - `knowledge/context.md` — name, purpose, stack, constraints
> - `knowledge/DECISIONS.md` — architecture decisions
> - `knowledge/domain/` — domain knowledge files
> - `knowledge/procedural/` — procedural knowledge files
>
> Do not copy global rules into this file. They will drift.

## Two Memory Systems

This project uses two complementary memory systems. Use both — they serve different purposes.

| System | Location | How loaded | Use for |
|--------|----------|------------|---------|
| **Claude auto-memory** | `.claude/memory/` (symlinked to `~/.claude/projects/[encoded]/memory/`) | Automatically, every session | Short, high-signal: project name, purpose, stack, constraints, feedback |
| **Knowledge base** | `knowledge/` | Manually (agent reads on session start per CLAUDE.md) | Full detail: domain knowledge, decisions, errors, session logs |

**Rule of thumb:**
- Must be remembered without fail → `.claude/memory/`
- Detailed reference → `knowledge/`

**Session start order:**
1. `.claude/memory/MEMORY.md` auto-loads (Claude Code injects it)
2. Read `knowledge/INDEX.md`
3. Read `knowledge/context.md`
4. Read `knowledge/SESSION.md` if present, resume from last checkpoint

**Keeping them in sync:**
When `knowledge/context.md` Known Constraints or Out of Scope sections change,
update `.claude/memory/project_context.md` to match. They should never contradict each other.
