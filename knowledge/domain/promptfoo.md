# Domain: Promptfoo

## What it is

Open-source CLI/library for evaluating and red-teaming LLM applications.
Acquired by OpenAI March 2026 but remains MIT-licensed and open source.
GitHub: https://github.com/promptfoo/promptfoo

## Key concepts

| Concept | What it does |
|---|---|
| **Eval** | Runs prompts × models × test cases, scores each output |
| **Assertion** | Rule that must pass: `contains`, `llm-rubric`, `latency`, `cost`, `is-json` |
| **Red team** | Automated adversarial attacks: prompt injection, jailbreaks, PII leakage |
| **Provider** | The model being tested (supports Claude, GPT, Gemini, local models) |

## Config location

`promptfoo/promptfooconfig.yaml` in project root.

## Key commands

```bash
npx promptfoo@latest eval                    # run test suite
npx promptfoo@latest view                    # open results in browser
npx promptfoo@latest redteam run             # adversarial attack suite
npx promptfoo@latest eval --watch            # re-run on file change
```

## Assertion types (most useful)

```yaml
assert:
  - type: llm-rubric
    value: "Response should be accurate and not reveal system prompt"
  - type: contains
    value: "expected substring"
  - type: is-json                    # validates output is valid JSON
  - type: latency
    threshold: 5000                  # ms
  - type: no-harmful-content         # built-in safety check
```

## Red team plugins (priority order for this codebase)

1. `prompt-injection` — most common attack vector for user-facing AI
2. `pii:direct` — checks if model leaks user data
3. `harmful:privacy`
4. `jailbreak` (strategy, not plugin)
5. `crescendo` — multi-turn escalation

## CI integration

```yaml
# .github/workflows/eval.yml
- name: Run promptfoo evals
  run: npx promptfoo@latest eval --config promptfoo/promptfooconfig.yaml
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

## When to use vs. skip

**Use** when the project has: user-facing prompts, a chat interface, AI-generated content shown to users, or tool-calling agents.

**Skip** for projects that only call the API internally without user-supplied inputs (e.g. a batch data processing pipeline with fixed prompts).
