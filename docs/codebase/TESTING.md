# Testing Patterns

## Core Sections (Required)

### 1) Test Stack and Commands

- Primary test framework: `pytest` (dev-only, in the `dev` dependency group that `uv sync` installs)
- Assertion/mocking tools: plain `pytest` asserts; no mocking framework
- Commands:

```bash
# Install core + dev dependencies into .venv
uv sync

# Run the full suite
uv run pytest -q

# Run a focused subset (utility helpers + engine constraints)
uv run pytest tests/test_engine_constraints.py tests/test_utils.py -q

# Lint (CI runs this too)
uv run ruff check .
```

- Timezone: `test_exporter_skips_entry_set_after_last_lock` and `test_effective_settings_block_names_sources` read times as local wall-clock and assume US Central. They fail on a machine set to another timezone; CI pins `TZ=America/Chicago`. Making them timezone-independent is left for a later spec.

### 2) Test Layout

- Test file placement pattern: `tests/` at the repo root, mirroring the `src/nba_optimizer/` module names (`tests/test_utils.py`, `tests/test_engine_constraints.py`). Small CSV fixtures live in `tests/fixtures/`.
- History note: an earlier `tests/` directory (`tests/test_late_swapper.py`, `tests/test_data/DKEntries.csv`) was removed in commit `f0498b1` ("chore: remove deprecated test data and scripts"). The current suite is a fresh, intentionally minimal baseline rather than a restoration of that code.
- Current state: `tests/test_utils.py`, `tests/test_engine_constraints.py`, and `tests/test_pipeline_artifacts.py` exist, covering shared parsing helpers, core LP constraints, and the explicit artifact handoff contract between pipeline stages.

### 3) Test Scope Matrix

| Scope | Covered? | Typical target | Notes |
|-------|----------|----------------|-------|
| Unit | Yes (partial) | `nba_optimizer.utils` parsing helpers (`extract_player_id`, `parse_game_time`, `read_ragged_csv`) | Deterministic, pure-function tests |
| Unit/Integration | Yes (partial) | `nba_optimizer.engine.generate_single_lineup`, `nba_optimizer.engine.LineupModel`, and the `_init_worker` / `_generate_batch` worker path | Exercises the LP solve directly with `randomness=0.0` against a tiny synthetic player pool; asserts roster size, salary band, positional eligibility, and min-games constraints; also checks fixture-slate objective equivalence of `LineupModel` against `generate_single_lineup` |
| Unit | Yes (partial) | `nba_optimizer.ranker.rank_lineups` | `tests/test_ranker.py`: totals, missing-player and 0.1 geomean floor, weighted rank order, average-rank ties, slot/Lineup_ID passthrough |
| Integration | Partial | `ranker.run()`, `exporter.run()`, `exposure_report._resolve_entries_file()` artifact handoff | Covered by `test_pipeline_artifacts.py` using synthetic temp-file fixtures. Full end-to-end pipeline (LP solve → rank → export) is not covered. |
| Unit/Integration | Yes | Stage control (O-13): `assembler.py`, `overrides.py`, `settings.py`, `orchestrator.run_pipeline` | `tests/test_assembler.py` (caps, floors, infeasible diagnosis, `min_unique` walk-down, top-N without a solver and the solver time limit on the 100-row 10/20 ranked fixture), `tests/test_overrides.py`, `tests/test_stages.py` (`--from/--to` runs with the engine stubbed to write the fixture pool; inheritance, carry rule, clears/reset) |
| Unit/Integration | Yes | Alternate-slate inputs (O-15): `inputs.py`, the slate-folder guard, per-slate finalize | `tests/test_inputs.py` and O-15 tests in `tests/test_stages.py`, `tests/test_slate.py`, `tests/test_capture.py` use a "night twin" of the 10/20 files (`conftest.make_twin`: every DK player ID + 10,000,000); `tests/test_docs.py` keeps the README settings table in GUI argument order |
| Unit/Integration | Yes | Nightly capture: `slate.py`, `records.py`, `capture.py` | `tests/test_slate.py`, `tests/test_records.py`, `tests/test_capture.py` run on trimmed real 2026-10-20 files in `tests/fixtures/2026-10-20/`; `tests/conftest.py`'s `opening_night` fixture copies them to a temp dir and applies their original modified times from `mtimes.json` (git doesn't keep mtimes) |
| E2E | No (manual) | Full pipeline | Verification is done by running the pipeline with real CSV inputs and inspecting output |

### 4) Mocking and Isolation Strategy

- No mocking. Tests call the real `generate_single_lineup()` worker and the real `nba_optimizer.utils` helpers against small, explicit, hand-built data (inline DataFrames or a tiny CSV fixture in `tests/fixtures/`).
- Tests are intentionally transparent and domain-relevant per project guidance: no opaque snapshot tests or broad mock-heavy scaffolding.

### 5) Coverage and Quality Signals

- Coverage tool + threshold: None configured
- Current reported coverage: Not measured
- Known gaps: `tests/test_ranker.py` now characterizes the scoring in `ranker.py`; the formatting logic in `exporter.py` is still untested (the artifact-handoff contract is tested). `exposure_report.py` report generation is fully untested, and `late_swapper.py` has only targeted coverage (`tests/test_late_swap.py`: game-key resolution, lock detection, `min_games`). Manual CSV-based verification is still required for real-slate behavior and these untested paths.

### 6) Evidence

- `tests/test_utils.py`, `tests/test_engine_constraints.py`, `tests/fixtures/ragged_sample.csv`
- `pyproject.toml`: `[project.optional-dependencies].dev` adds `pytest`
- Git churn output (scan): `tests/test_late_swapper.py` appears in high-churn list but no longer exists
- Commit `f0498b1`: "chore: remove deprecated test data and scripts"
