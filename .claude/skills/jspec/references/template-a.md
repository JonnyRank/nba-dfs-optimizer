<!-- Managed by nba-dfs-devkit — edit there, then run sync.py -->
# Spec: <ID> — <title>

| Field | Value |
|---|---|
| Repo(s) | nba-dfs-optimizer / bigdataball-data / nba-dfs-stats-lab / nba-dfs-devkit (several: list them in rollout order) |
| Phase | <roadmap phase, or "Engineering hygiene"> |
| Depends on | <IDs that must be merged first> |
| Unblocks | <IDs waiting on this> |
| Status | DRAFT <date> → LOCKED <date> |
| Spec author / date | <model + date> |
| Revisions | — (after locking: one dated entry per change, saying what changed and which sections) |

## 1. Purpose
One paragraph: what this adds, why now, and which roadmap finding or decision motivates it. Reference roadmap section numbers, don't restate them.

## 2. Context to load before coding
Exact file paths the coding session must read first (context map docs, the modules being touched, existing tests that establish conventions). Keep to what is actually needed — every file listed costs tokens on every turn.

## 3. Decisions locked
Numbered list. Each line: the decision, and one clause of why. These are not up for renegotiation in the coding session.

## 4. Out of scope
Explicit. Anything a reasonable implementer might be tempted to add. Include "not in this spec — see <ID>" pointers where the work exists elsewhere.

## 5. Interfaces
### 5.1 Data
DDL for every new or altered table/column, with types, keys, nullability, and one-line semantics per column. For files: exact name pattern, location, format, example row.
### 5.2 Code
Function / class / CLI signatures with types and defaults. Which existing functions are modified and how their contract changes (or that it doesn't).
### 5.3 Config
New config keys, defaults, and where they're read. CLI overrides and precedence order (CLI > sidecar/run file > config > hardcoded default).

## 6. Behavior
Rules, in the order they apply. Edge cases with the required outcome. Error handling: what fails loud (exit code / exception), what warns and continues, what is silently skipped and logged.

## 7. Acceptance criteria
Every line is checkable by a machine or a single SQL query.
- Tests: `tests/test_<module>.py` — list each test by name and what it asserts.
- Gates: SQL queries with expected results (row counts, uniqueness, no-NULL checks, reconciliation against a known source).
- Smoke: a command to run end-to-end and the expected observable output.
- Non-functional: runtime bound if relevant; `ruff` clean; existing test suite still green.

## 8. Implementation notes (non-binding)
Hints, pointers to reusable code, known hazards (schema drift, ID types, parallelism/seeding). The coding session may deviate here if it explains why.

## 9. Open questions
Must be empty before Status → LOCKED. If it isn't empty, the spec goes back to Jonny.

## 10. Status handoff
The status jship commits in the PR once the review says GO: the `plans/README.md` row (`<ID> | <short title> | DONE ✓ (PR #n)`), and a `CLAUDE.md` Status line only if something else is still in flight. If the spec takes several PRs in one repo, say which one is last; the earlier ones write `IN PROGRESS (PR #n)`.
