# Status history — nba-dfs-optimizer

Moved out of `CLAUDE.md` by R-1 (2026-12-10) so the always-loaded guide stays short. Not loaded automatically; current status is in `plans/README.md`.

## Feature notes by spec (as written in CLAUDE.md before R-1)

### Nightly capture (O-0)

Nightly capture (O-0) is in place.
- **Folders:** each night has a slate folder under `NBA_DATA_ROOT` containing `slate.json` (locks and games), copies of the inputs, a run-record JSON next to each ranked CSV, and entry sets L0…Ln.
- **Commands:** `nba-dfs-capture finalize` searches the night's downloads and projections, assigns them to locks by modified time, checks them against the final DKEntries, and writes `slate-entries.csv`. `record` pins a file by hand.
- **Engine:** it's seeded with `--seed`.
- **Backfill:** 2026-10-20 has been backfilled.

### Stage control (O-13)

- `nba-dfs-optimizer --from {rank,assemble,export} [--to …]` reruns part of the pipeline on tonight's slate folder.
- Settings carry forward. Typed overrides last until the export changes that player. Clear them with `--clear-overrides`, `--clear-caps` or `--reset-settings`.
- `--proj/--own` overrides; assemble is a rank-sum ILP with `--max/--min/--max-all`, writing `assembled-lineups-*.csv/.json`.
- Export takes the assembly and its entry set records `assembly_id`.
- The Gooey GUI shares the same argument definitions.
- On a finished slate, `--from rank` uses the parent run's projections and a full run uses the folder's newest L0 copy; `--no-slate-folder` keeps an experiment out of the night's capture.

### Uniqueness at assemble (O-14)

- The engine writes every generated lineup. `-u/--min_unique` is applied at assemble by walking the ranked pool: of two lineups sharing more than 8−u players, the better-ranked stays. The O-13 caps ILP then picks from the survivors; with no caps it takes the top N without a solver.
- The solver has a 10 s limit and reports `proven_optimal`. `-u` carries forward like the caps; the GUI box is pre-filled with 1.

### Alternate slates (O-15)
- `--slate-type` picks the projections folder (`NBA_PROJS_DIR` for main, `<NBA_PROJS_DIR>-<type>` or `NBA_PROJS_DIR_<TYPE>` otherwise); the newest file by name timestamp is used, and files named for another type are skipped.
- `--entries` (GUI file chooser) defaults to the newest `DKEntries*.csv` download from the last 24 h matching those projections. DKEntries↔projections and DKEntries↔slate-folder ID checks run before anything is written.
- `nba-dfs-capture finalize` with no arguments finalizes every slate of the night.

## Test suite map (from AGENTS.md before R-1)

A deterministic pytest baseline exists:
- `tests/test_utils.py` — shared parsing/loader helpers (`parse_dk_entries`, `merge_player_pool`, etc.).
- `tests/test_engine_constraints.py` — core `engine.generate_single_lineup` LP constraints (roster size, salary band, positional eligibility, `min_games`), plus the persistent `LineupModel` and the worker batch path (`_init_worker` / `_generate_batch`).
- `tests/test_late_swap.py` — late-swap game-key resolution, lock detection, and enforced `min_games`.
- `tests/test_pipeline_artifacts.py` — explicit artifact handoff between stages (ranker/exporter/exposure_report honor passed-in paths over "latest file").
- `tests/test_ranker.py` — `ranker.rank_lineups` scoring semantics (totals, 0.1 geomean floor, weighted rank order, ties).
- `tests/test_assembler.py`, `tests/test_overrides.py`, `tests/test_stages.py` — stage control (O-13): exposure-cap assembly on the 10/20 ranked fixture, overrides, `--from/--to` runs and inherited settings.
- `tests/test_inputs.py`, `tests/test_docs.py` — alternate-slate inputs (O-15) on a "night twin" of the 10/20 files (`conftest.make_twin`), and the README settings table kept in GUI argument order.
- `tests/test_slate.py`, `tests/test_records.py`, `tests/test_capture.py` — nightly capture on the real 2026-10-20 files (lock numbering, file classification, blend check, finalize chain verification, `record` checks). The engine seed is covered in `tests/test_engine_constraints.py`; run records and L0 entry sets in `tests/test_pipeline_artifacts.py`.
