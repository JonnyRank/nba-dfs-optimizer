# Technology Stack

## Core Sections (Required)

### 1) Runtime Summary

| Area | Value | Evidence |
|------|-------|----------|
| Primary language | Python 3.14 (`.python-version`) | all source files |
| Runtime + version | CPython 3.14 locally and in CI; >=3.13 supported (cloud fallback, CI) | `.python-version`, `pyproject.toml:requires-python` |
| Package manager | uv (`.venv`, `uv.lock`) | `uv.lock`, `pyproject.toml` |
| Module/build system | Standard `src/` layout with `__init__.py` packages | `src/nba_optimizer/__init__.py` |

### 2) Production Frameworks and Dependencies

| Dependency | Version | Role in system | Evidence |
|------------|---------|----------------|----------|
| pandas | 3.0.1 | DataFrame manipulation for player data, lineups, CSV I/O | `pyproject.toml` |
| numpy | 2.4.2 | Random projection simulation, geometric mean calculations | `pyproject.toml` |
| PuLP | 3.3.0 | Linear programming model formulation | `pyproject.toml` |
| highspy | 1.15.1 | HiGHS LP solver backend for PuLP | `pyproject.toml` |
| python-dotenv | 1.2.2 | Load `.env` file for path configuration | `pyproject.toml`, `src/nba_optimizer/config.py` |
| Gooey | 1.0.8.1 | Desktop GUI wrapper around argparse (`gui` extra, and the Windows-only default `gui` group) | `pyproject.toml`, `scripts/run_optimizer_gui.py` |
| wxPython | 4.2.5 | GUI toolkit required by Gooey (`gui` extra, and the Windows-only default `gui` group) | `pyproject.toml` |
| six | 1.17.0 | Imported by Gooey but not declared by it; pinned next to Gooey so the GUI starts (`tests/test_gui_deps.py`) | `pyproject.toml` |

### 3) Development Toolchain

| Tool | Purpose | Evidence |
|------|---------|----------|
| uv | Environment, lockfile, running tools (`uv run`) | `uv.lock` |
| pytest 9.1.1 | Dev-only test runner for `tests/` (deterministic baseline suite) | `pyproject.toml` `[dependency-groups].dev` |
| ruff 0.15.18 | Lint: defaults + import sorting (`I`), target py313; same config in all NBA repos | `pyproject.toml` `[tool.ruff]` |
| GitHub Actions | `ci.yml`: `uv sync --locked`, shared-file check, ruff, pytest on 3.13 and 3.14 | `.github/workflows/ci.yml` |

### 4) Key Commands

```bash
# Install core + dev tools into .venv (plus the GUI on Windows: default `gui` group, win32-only markers)
uv sync

# Run full pipeline (CLI)
python scripts/run_optimizer.py -n 2500 -r 0.25

# Run with GUI
python scripts/run_optimizer_gui.py

# Run late swap
python scripts/run_optimizer.py --late_swap

# Run the test suite and the linter
uv run pytest -q
uv run ruff check .
```

### 5) Environment and Config

- Config sources: `.env` (loaded via `python-dotenv`), `src/nba_optimizer/config.py` (constants)
- Required env vars: `NBA_ENTRIES_PATH`, `NBA_PROJS_DIR`, `NBA_LINEUP_DIR`, `NBA_OUTPUT_DIR`
- Optional (nightly capture, O-0): `NBA_DATA_ROOT` (per-slate folders; unset = legacy `exports/` layout), `NBA_DOWNLOADS_DIR` (searched by `nba-dfs-capture finalize`; default `~/Downloads`)
- Deployment/runtime constraints: Local-only execution on Windows. Paths reference `C:\Users\jrank\Downloads` and Google Drive.

### 6) Evidence

- `pyproject.toml`, `uv.lock`, `.python-version`
- `.env.example`
- `src/nba_optimizer/config.py`
