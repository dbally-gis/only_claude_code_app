---
type: procedural
last_updated: <!-- YYYY-MM-DD -->
---

# Project Setup

## First-Time Setup

```bash
# 1. Clone or copy the project
cd /path/to/project

# 2. Initialize git, create .env, set up venv, optionally push to GitHub
./init-repo.sh

# 3. Activate the virtual environment
source .venv/bin/activate

# 4. Fill in your API keys
# Edit .env — see .env.example for required keys

# 5. Install dev dependencies (for testing and linting)
pip install -r requirements-dev.txt

# 6. Verify the project is healthy
make health
```

## Daily Workflow

```bash
source .venv/bin/activate   # activate environment
make run                    # run the project
make test                   # run tests
make health                 # audit project integrity
```

## Adding a New Dependency

```bash
pip install <package>
pip freeze | grep <package> >> requirements.txt   # or requirements-dev.txt
```

## Running Execution Scripts

```bash
# Always dry-run first
python3 execution/script_name.py --dry-run

# Then run for real
python3 execution/script_name.py
```

## Common Fixes

| Problem | Fix |
|---------|-----|
| `.env` missing | `cp .env.example .env` then fill in keys |
| Module not found | `source .venv/bin/activate && pip install -r requirements.txt` |
| Tests failing | Check `knowledge/ERRORS.md` for known issues |
| Permission denied on init-repo.sh | `chmod +x init-repo.sh` |
