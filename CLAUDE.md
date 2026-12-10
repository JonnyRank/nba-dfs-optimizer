# NBA DFS Optimizer — Project guide

## Purpose
Generates, ranks and exports NBA lineups for DraftKings: an LP engine (PuLP + HiGHS) builds a lineup pool, the ranker scores it, assemble picks entries under exposure caps, and export writes the upload CSV. It also captures each night's slate (inputs, run records, entry sets) for later analysis. Runs locally on Windows (CLI or the Gooey GUI).

## Status
- R-1 done.
  - uv (`.venv`, `uv.lock`) and Python 3.14.
  - ruff + pytest CI.
  - Shared Claude config comes from nba-dfs-devkit; don't edit shared files here.
  - Status lives in `plans/README.md`.
- Shipped: O-0 nightly capture, O-13 stage control, O-14 uniqueness at assemble, O-15 alternate slates (feature notes: [docs/STATUS-HISTORY.md](docs/STATUS-HISTORY.md)).
- Status table: [plans/README.md](plans/README.md). Ideas scratchpad: `BACKLOG.md`.

## Commands
- `uv sync` — install into `.venv` from `uv.lock` (dev tools always; the GUI on Windows only, via the default `gui` group).
- `uv run pytest -q` · `uv run ruff check .`
- Entry points (`[project.scripts]`): `nba-dfs-optimizer` (full run, `--from/--to` stages, `--late_swap`), `nba-dfs-optimizer-gui`, `nba-dfs-capture finalize|record`. Jonny runs them bare in VS Code's terminal with `.venv` activated.
- Examples: `nba-dfs-optimizer --from rank -pw 0.7 -gw 0.3` (re-rank tonight's pool); `nba-dfs-optimizer --from assemble --max "Dylan Harper=80"`.
- Each package module also has a `main()` (`python -m nba_optimizer.<module>`).

## Architecture
A sequential, file-based pipeline. `cli.py` → `orchestrator.py` passes each stage's output path to the next:
1. `engine.py` generates the pool → `ranker.py` ranks it → `assembler.py` picks entries (`-u/--min_unique`, exposure caps) → `exporter.py` writes the DK upload → `exposure_report.py` prints exposures.
2. `late_swapper.py` is the separate late-swap path.
3. Nightly capture (O-0): `slate.py` (`slate.json`, lock numbering), `records.py` (run records, entry sets), `capture.py` (`nba-dfs-capture`).
4. Stage control (O-13): `overrides.py` (`--proj/--own`), `settings.py` (`--from/--to`, inherited settings). `cli.add_pipeline_args` is shared by the CLI and GUI.
5. Alternate slates (O-15): `inputs.py` picks projections (`--slate-type`) and DKEntries, with ID checks before anything is written.
6. `utils.py` holds the shared player-pool loader (`parse_dk_entries`, `merge_player_pool`) and file helpers.

Keep responsibilities in those modules; don't move export, ranking or report logic into the engine. Details: [ARCHITECTURE](docs/codebase/ARCHITECTURE.md) · [STRUCTURE](docs/codebase/STRUCTURE.md) · [STACK](docs/codebase/STACK.md) · [CONVENTIONS](docs/codebase/CONVENTIONS.md) · [TESTING](docs/codebase/TESTING.md) · [INTEGRATIONS](docs/codebase/INTEGRATIONS.md) · [CONCERNS](docs/codebase/CONCERNS.md).

## Conventions
- `src/` layout; entry points are declared in `[project.scripts]`.
- Tests mirror module names (`tests/test_<module>.py`); fixtures in `tests/fixtures/` (CSVs are kept byte-exact by `.gitattributes`). New tests must be transparent and tied to real optimizer behavior, not coverage padding.
- Progress and errors are `print()`-based unless a spec introduces logging.
- Inside `src/nba_optimizer/`, relative imports (`from . import config`); `scripts/` import the installed package.
- Naming: `snake_case` files and functions, `UPPER_SNAKE_CASE` constants, `df_` prefix for DataFrames, `_dict`/`_map` suffix for lookups.
- ruff: defaults + import sorting; anything it can't auto-fix gets `# noqa: <code>`, never a blanket ignore.
- Modules over ~600 lines (`capture.py`, `engine.py`) are split when they're next changed for a feature, not before.
- Local shell is Windows PowerShell: use PowerShell syntax for commands Jonny runs.
- Two tests assume US Central local time (CI pins `TZ`); see [TESTING](docs/codebase/TESTING.md).

## Rules and pitfalls
- No data files committed (DK/Stok CSVs, outputs, `.env`); test fixtures are the exception.
- Orchestrated runs hand off explicit paths; standalone `python -m nba_optimizer.<module>` falls back to the latest file on disk, so stale outputs from a failed run can be picked up there.
- Player-pool loading is one path (`utils.parse_dk_entries` / `merge_player_pool`): engine and ranker merge `how="inner"`, late_swapper `how="left"` with `derive_game_key`. If you change parsing, confirm both modes.
- `engine.py` and `late_swapper.py` are the riskiest files (large, partly tested). `min_unique` is applied in `assembler.py`, not the engine.
- `exporter.py` and `exposure_report.py` are mostly untested: verify against real CSVs.
- Doc refreshes ignore `scripts/run_optimizer_pysimplegui.py`; `deprecated/` is excluded from ruff.

## Cloud sessions
- The shared `SessionStart` hook installs a current uv and runs `uv sync` (Python 3.14, or 3.13 if 3.14 can't be downloaded). The GUI isn't installed there (Windows-only markers).
- Local-only paths in `.env` don't exist in the cloud: tests use `tests/fixtures/`.

@.claude/WORKFLOW.md
