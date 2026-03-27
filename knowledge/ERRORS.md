# Error Log

## Deterministic Errors

<!-- Bad schema, wrong type, missing field, unexpected API response shape -->
<!-- Conclude immediately — graduate finding to domain/ or procedural/ once confirmed -->

<!-- Example entry:
### 2026-01-15 — KeyError on 'items' in fetch_data.py
**Error:** `KeyError: 'items'` at execution/fetch_data.py:47
**Cause:** API returns `{'results': [...]}` not `{'items': [...]}` when query is empty
**Fix:** Check for both keys; default to empty list if neither present
**Graduated to:** knowledge/domain/api.md → "Empty query response shape"
-->

## Infrastructure Errors

<!-- Timeout, rate limit, network failure, auth expiry -->
<!-- Log only — no conclusion until a pattern emerges across multiple occurrences -->

<!-- Example entry:
### 2026-01-20 — 429 from OpenAI during batch run
**Error:** HTTP 429 Too Many Requests
**Context:** Running 50 requests in parallel with no delay
**Pattern?** First occurrence — watching for recurrence
-->
