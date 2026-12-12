---
name: jship
description: Run the NBA DFS repos' working routine (.claude/WORKFLOW.md) for one LOCKED spec, in each repo it names — branch, implement, commit, PR, watch CI and the reviewer to GO, merge on Jonny's word, clean up.
argument-hint: '<spec ID like O-16, or a path to the spec> — omit on a feature branch to resume'
disable-model-invocation: true
---

<!-- Managed by nba-dfs-devkit — edit there, then run sync.py -->
# jship

Run the routine in `.claude/WORKFLOW.md` for one spec, end to end. There is no plan to approve first: read, then work. Only Jonny starts this skill, and only Jonny approves the merge.

## 1. Find the spec

- **Argument is an ID** (`O-16`, `R-1`): resolve it to `C:\Users\jrank\Dev\specs\<ID>-*.md` (locally) and read it. If no file or several match, list what you found and ask.
- **Argument is a path:** read it.
- **Cloud session** (`CLAUDE_CODE_REMOTE=true`): the specs folder isn't available. Ask Jonny to paste or attach the spec, then continue.
- **No argument:** resume (§3).

Check the spec's Status says LOCKED. If it doesn't, stop and say so.

## 1a. Started outside a repo (cross-repo mode)

When the session's folder isn't a git work tree (`git rev-parse --is-inside-work-tree` fails), as in a local session started in `C:\Users\jrank\Dev`:

- Read the spec's `Repo`/`Repos` field. Each repo is the folder of that name under `C:\Users\jrank\Dev`. Run every `git`, `uv` and `gh` command in that repo's folder (`git -C <repo>`, `uv --project <repo>`, `gh … --repo JonnyRank/<repo>` or from that folder), never in `Dev`.
- **One repo named:** run §2 in that repo.
- **Several named:** run §2 once per repo, in the order the spec's rollout gives (else the order the field lists them). Each repo gets its own branch and PR, and is merged on Jonny's word before the next one starts.
- **A repo the spec commits to directly** (like `nba-dfs-devkit`, R-1 §3.17): commit on `main` and push, with no branch or PR. Run its own checks before committing, and put the status change (if the repo has a `plans/README.md`) in that commit.
- Cloud sessions keep the single-repo routine; this mode is local only.

## 2. Run the routine

1. **Start.** `git switch main`, `git pull`, `git switch -c <type>/<ID>-<slug>`. Refuse to start if the tree is dirty; say what's uncommitted.
2. **Implement.** Read the spec (Revisions row included) and the files its §2 lists, nothing else unless the spec sends you there. §3 and §5 are binding. When something isn't covered, stop and ask. Order: schema/DDL → core function with tests → wiring/CLI → smoke run.
3. **Commit.** Before each commit: `uv run ruff check .` and `uv run pytest -q`, both clean. Conventional message tagged with the ID.
4. **PR.** `git push -u origin <branch>`, then open the PR from `.github/pull_request_template.md` with the evidence filled in (pytest/ruff output, every §7 line and how it's met). Use `gh pr create` locally; in the cloud use the REST route in §4. Push nothing more until the reviewer has started: a push before then makes it stop without reviewing.
5. **Watch** (§4) until CI passes and the reviewer's comment ends in **GO**. Fix findings with new commits (never force-push a reviewed branch), then watch again. If you disagree with a finding, say why in a PR comment instead of changing code. Once the review says GO, commit the status per the spec's §10 as `docs(<ID>): status` and push it: the `plans/README.md` row reads `DONE ✓ (PR #<n>)`, or `IN PROGRESS (PR #<n>)` if §10 says a later PR in this repo finishes the spec; update `CLAUDE.md` Status only if §10 says so. Wait for CI on it. The reviewer doesn't re-run on it, and its GO stands. The status lands with the merge, so nothing is committed after it.
6. **Ask to merge.** Summarise: CI state, the reviewer's verdict, each §7 line with its evidence, and any deviations. Then wait. Merge only when Jonny approves this PR's merge in a message sent after that summary. The approval can share the message with other instructions ("merge, then start bigdataball"): merge first, then do the rest. "Looks good", a question, or an approval sent before the summary isn't approval; if you're unsure, ask. Pass the PR number to the merge command. Merge commands run without a permission prompt; settings deny `--auto` and `--admin`, and never enable auto-merge another way.
7. **After merge.** `git switch main`, `git pull`, `git branch -d <branch>` (GitHub deletes the remote branch). Don't commit to `main`: the status landed with the merge. Stop watching the PR (cloud: unsubscribe). Finish with a short summary: what was built, what deviated and why, and anything noticed for a future spec (don't fix it now).

## 3. Resume (no argument)

On `main` with no argument: ask which spec. On a feature branch, find the stage and report it in one line before continuing. Outside a repo (§1a): ask which spec, then report each repo it names in one line, `<repo>: <stage>`, using the table below in that repo (`Not started`, `Committed to main` for a direct-commit repo, or `Done` after cleanup), and continue with the first one that isn't done:

| What you find | Stage | Next |
|---|---|---|
| Uncommitted changes, or commits not pushed | Implement / Commit | finish, test, commit, push |
| Pushed, no PR (`gh pr list --head <branch>`) | PR | open it |
| PR open, CI running or reviewer pending | Watch | keep watching |
| PR open with failing CI or NO-GO findings | Fix | address them |
| PR open, CI green, review GO, no `docs(<ID>): status` commit on the branch | Status | commit and push it (step 5) |
| PR open, CI green, review GO | Merge | ask Jonny |
| PR merged | After merge | clean up |

Read the spec ID from the branch name.

## 4. Watching CI and the reviewer

- **Cloud:** subscribe to the PR's activity and act on events as they arrive. Use `gh api` REST endpoints; GraphQL returns 403 there (so `gh pr view/checks/create` may fail). Useful routes:
  - checks: `gh api repos/{owner}/{repo}/commits/<sha>/check-runs`
  - reviews and comments: `gh api repos/{owner}/{repo}/issues/<n>/comments`, `.../pulls/<n>/reviews`, `.../pulls/<n>/comments`
  - create PR: `gh api repos/{owner}/{repo}/pulls -f title=... -f head=... -f base=main -f body=...`
- **Local (Windows):** poll the same REST endpoints every 30 s for up to 20 minutes after each push, then stop and report. Nothing runs between Jonny's messages: later GitHub activity needs "check the PR" or `/jship`.
- A comment like `@claude full review` is a trigger for the reviewer GitHub Action, not a task for this session. Wait for the reviewer's comment.
- **The reviewer verdict** is the last GO / NO-GO in the Claude reviewer's comment on the newest commit before the `docs(<ID>): status` commit.
