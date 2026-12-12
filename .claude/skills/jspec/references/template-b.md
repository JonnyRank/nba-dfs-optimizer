<!-- Managed by nba-dfs-devkit — edit there, then run sync.py -->
# Investigation: <ID> — <title>

| Field | Value |
|---|---|
| Repo(s) | nba-dfs-stats-lab (analysis code lives here; ops DB read-only via ATTACH) |
| Phase | ... |
| Depends on | <I-* infrastructure IDs, prior investigations> |
| Feeds | <O-* features or later investigations that consume the result> |
| Status | DRAFT <date> → LOCKED <date> (progress after that is tracked in `plans/README.md`) |
| Revisions | — (after locking: one dated entry per change, saying what changed and which sections) |

## 1. Question
One sentence. If it can't be one sentence, it's two investigations.

## 2. Hypothesis and what would change our behavior
State the expected finding *and* the decision rule in advance:
"If <metric> improves by ≥ <threshold> over <baseline>, ship <O-ID> with <setting>; otherwise <alternative>."
Pre-registering this is the point — it stops results from being read as whatever is convenient.

## 3. Data
Tables/columns, date range, filters (regular season only; `off_slate` excluded; walk-forward as-of rule stated explicitly), sample size expected. Any known data-quality caveat that could bias the answer (e.g. `player_absences` completeness → M-0).

## 4. Baselines
The naive comparators the result must beat. Minimum: season-to-date mean, last-N mean, salary-implied — or whatever the roadmap lists for that series.

## 5. Method
Model / statistic, validation scheme (walk-forward by slate date; cluster bootstrap by slate for CIs), library. Keep to what's in the toolbox table unless there's a reason.

## 6. Metrics
Primary metric (one). Secondary diagnostics. All lineup-level metrics are defined on the entered set (top-40) unless the spec says otherwise.

## 7. Deliverables
- `reports/<ID>-<slug>.md`: findings in ≤ 1 page, decision rule outcome stated explicitly, plots as files.
- `analysis/<module>.py` for any reusable computation (tested); notebooks are scratch, not deliverables.
- If the decision rule fires: a follow-up build spec ID.

## 8. Acceptance
- The report answers §1 with a number and a CI.
- The decision rule in §2 is evaluated and its outcome stated.
- Reusable code has tests; the run is reproducible from a single command (seeded where randomness is involved).

## 9. Open questions
Must be empty before LOCKED.

## 10. Status handoff
The status jship commits in the PR once the review says GO: the `plans/README.md` row (`<ID> | <short title> | DONE ✓ (PR #n)`). If the investigation takes several PRs, say which one is last; the earlier ones write `IN PROGRESS (PR #n)`.
