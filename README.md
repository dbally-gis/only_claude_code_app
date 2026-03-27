# [Project Name]

<!-- Replace this line with a one-sentence description of what this project does. -->

## Quick Start

```bash
# 1. Initialize git, create .env, set up Python venv
./init-repo.sh

# 2. Activate environment and fill in API keys
source .venv/bin/activate
# Edit .env — see .env.example for required keys

# 3. Verify everything is set up correctly
make health
```

## Usage

```bash
make run         # run main entry point
make test        # run test suite
make check       # lint + typecheck + tests
make dry-run     # dry-run all execution scripts
make help        # see all available commands
```

## Architecture

This project uses a 3-layer architecture:

```
directives/     Layer 1 — What to do (Markdown SOPs)
  (you, AI)     Layer 2 — Decision-making (reads directives, delegates to scripts)
execution/      Layer 3 — How to do it (deterministic Python scripts)
```

```
.
├── AGENTS.md              # AI agent instructions
├── CONTRIBUTING.md        # How to add directives and scripts
├── Makefile               # Standard commands
├── directives/            # Task SOPs — one file per workflow
├── execution/             # Deterministic scripts — all logic lives here
├── src/                   # Main application source
├── tests/                 # Automated tests
├── scripts/               # Utility scripts (health_check.py, etc.)
├── knowledge/             # Persistent project knowledge
│   ├── INDEX.md           # Navigation index
│   ├── domain/            # What things are
│   ├── procedural/        # How to do things
│   ├── ERRORS.md          # Error log
│   ├── SESSION.md         # Active session state
│   └── DECISIONS.md       # Architecture decisions
├── task.md                # Current objective and progress log
├── .env.example           # Required environment variables
└── .tmp/                  # Temporary outputs (gitignored)
```

## Setup Details

See `knowledge/procedural/setup.md` for full setup instructions.

## Contributing

See `CONTRIBUTING.md` for how to add directives, execution scripts, and tests.
