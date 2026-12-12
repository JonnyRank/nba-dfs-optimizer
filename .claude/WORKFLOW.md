<!-- Managed by nba-dfs-devkit — edit there, then run sync.py -->
# Working agreement (all NBA DFS repos)

Every change is implemented from a LOCKED spec and goes through one routine. `/jspec` drafts a spec; `/jship <spec>` implements a locked one, and "follow our normal workflow" means the same thing. Don't use the built-in `/ship` or `/steward` in these repos. From a session started in `Dev`, `/jship` runs this routine in each repo the spec names, one at a time.

## Routine

1. **Start.** `git switch main && git pull`, then create `<type>/<spec-id>-<slug>` (for example `feat/O-16-late-swap-caps`). Types: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`.
2. **Implement.** Read the spec, including its Revisions row, and the files its §2 lists. §3 decisions and §5 interfaces are binding; §8 notes are hints (say in one line why if you deviate). When the spec doesn't cover something, stop and ask Jonny.
3. **Commit.** Run `uv run ruff check .` and `uv run pytest -q` first. Conventional message tagged with the spec ID, for example `feat(O-16): cap late-swap exposure`.
4. **PR.** Push and open it from `.github/pull_request_template.md`. Put the test evidence (pytest and ruff output) and every §7 line's evidence in the PR body. Watch CI and the Claude reviewer, and address findings until the review says GO. Once the review says GO, push a `docs(<spec-id>): status` commit that sets `plans/README.md` (and `CLAUDE.md` Status, if the spec's §10 says so) to the status the merge will make true, with the PR number; not before, because a push before the reviewer starts stops it.
5. **Merge.** Only when Jonny approves it, in a message after the ask-to-merge summary; the approval can come with other instructions. Merge commands don't prompt. Never use `--auto` or `--admin`, or turn on auto-merge any other way.
6. **After merge.** Delete the local branch (GitHub deletes the remote one), `git switch main && git pull`, and stop watching the PR. Nothing is committed to main.

## Shared files

Files listed in `.shared-manifest.json` (this file, `.claude/settings.json`, the hooks and skills, `ci.yml`, `claude-auto-pr-once.yml`, the PR template, `.gitattributes`, `.worktreeinclude`, and the `# >>> shared` block of `.gitignore`) come from `nba-dfs-devkit`. Don't edit them here: CI fails with "shared file changed". Edit them in the devkit, run `python sync.py`, and commit each repo.

## Commands

- `uv sync` — install or update `.venv` from `uv.lock`.
- `uv run pytest -q` — tests.
- `uv run ruff check .` (`--fix` to apply safe fixes) — lint.
- `python .claude/check_shared.py` — verify the shared files.
