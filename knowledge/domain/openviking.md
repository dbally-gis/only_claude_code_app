# Domain: OpenViking

## What it is

Open-source context database from ByteDance/VolcEngine (Jan 2026).
Manages agent memory, resources, and skills through a filesystem paradigm
with a tiered loading system (L0/L1/L2) that dramatically reduces token consumption.

GitHub: https://github.com/volcengine/OpenViking
Docs: https://openviking.ai/docs
PyPI: `pip install openviking`

## How it fits this architecture

OpenViking is a **workspace-level** tool, not per-project.
It runs as a local server and stores context in a shared workspace.

| Existing system | OpenViking equivalent | When to use which |
|---|---|---|
| `knowledge/SESSION.md` | `viking://memory/session/` | SESSION.md = human-readable log; OpenViking = agent runtime memory |
| `knowledge/domain/*.md` | `viking://resources/domain/` | Markdown files stay as source of truth; OpenViking indexes them for fast retrieval |
| `.agent/skills/` | `viking://skills/` | Skills files stay local; OpenViking loads them on demand with tiered context |

**Rule:** OpenViking augments — never replaces — the `knowledge/` directory system.
The markdown files in `knowledge/` remain the authoritative, human-readable record.
OpenViking makes that knowledge available to agents more efficiently across long sessions.

## Tiered loading (L0/L1/L2)

- **L0** — Always in context: project identity, active directives
- **L1** — Loaded on first reference: domain knowledge files, skill definitions
- **L2** — Loaded on demand: deep memory, historical session data, large resources

This is why it reduces token cost: only what's needed is loaded.

## Setup (one-time, workspace level)

```bash
# Install
pip install openviking --upgrade

# Create config
mkdir -p ~/.openviking
cat > ~/.openviking/ov.conf << 'EOF'
{
  "storage": {
    "workspace": "/Users/danielbally/.openviking/workspace"
  },
  "embedding": {
    "dense": {
      "provider": "openai",
      "api_key_env": "OPENAI_API_KEY",
      "model": "text-embedding-3-small",
      "dimension": 1536
    }
  },
  "vlm": {
    "provider": "litellm",
    "model": "claude-sonnet-4-6"
  }
}
EOF

export OPENVIKING_CONFIG_FILE=~/.openviking/ov.conf

# Start server (runs on http://localhost:1933)
openviking-server
```

## Using OpenViking in execution scripts

```python
from openviking import VikingClient

client = VikingClient(base_url="http://localhost:1933")

# Write a memory
client.memory.write("viking://projects/my-project/session/", {
    "checkpoint": "2026-03-20 14:00",
    "status": "completed data fetch",
    "next": "run analysis"
})

# Read it back
context = client.memory.read("viking://projects/my-project/session/")

# Retrieve relevant knowledge given a query
results = client.resources.search(
    query="how to handle rate limiting",
    namespace="viking://projects/my-project/domain/"
)
```

## Namespace convention for this workspace

```
viking://projects/{project-name}/memory/      # session memory
viking://projects/{project-name}/domain/      # indexed domain knowledge
viking://projects/{project-name}/skills/      # skill definitions
viking://workspace/shared/                    # cross-project shared knowledge
```

## When to actually use it

Use OpenViking for:
- **Long unattended runs** where session context would otherwise be lost mid-run
- **Cross-session agent memory** that needs to persist and compound across days
- **Large projects** where `knowledge/` files are numerous and token cost is a real concern

Skip it for:
- Simple, short Claude Code sessions (the built-in `knowledge/SESSION.md` pattern is sufficient)
- Projects without repeated agent runs across sessions
