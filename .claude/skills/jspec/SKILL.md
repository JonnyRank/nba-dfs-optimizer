---
name: jspec
description: Draft a spec for a new feature or investigation in the NBA DFS repos — ask the open questions first, write it from Template A or B as a DRAFT, and lock it on Jonny's word. Writes no code.
argument-hint: '<roadmap or backlog ID, a one-line idea, or a path to a DRAFT spec to continue>'
disable-model-invocation: true
---

<!-- Managed by nba-dfs-devkit — edit there, then run sync.py -->
# jspec

Turn an idea into a spec that `/jship` can implement. You write a spec, not code: no branches, commits, or edits to anything but the spec file. Only Jonny starts this skill, and only Jonny locks a spec.

## 1. Start

- **An ID or an idea:** if it's a roadmap or backlog item you can't read, ask Jonny to paste it.
- **A path to a DRAFT spec:** read it and continue at §3 with its §9.
- **No argument:** ask what to spec.

Template: A (`references/template-a.md`) for a build item: code that ships (I-, O-, R-, G-…). B (`references/template-b.md`) for an investigation (P-, V-, M-, C-, L-, W-, S-, X-).

ID: the roadmap ID if there is one; otherwise the next free number in its series (check `C:\Users\jrank\Dev\specs` and, in the claude.ai Project, the roadmap's spec index).

## 2. Learn the ground

Read what the decisions need, no more: the repo's `CLAUDE.md`; `docs/codebase/ARCHITECTURE.md`, `STRUCTURE.md` and `CONVENTIONS.md` where they exist; the modules the item touches; and any spec it depends on. From a session started in `Dev`, read across repos as needed.

## 3. Ask before writing

As a short bullet list Jonny can scan: what you believe the item requires, the template and ID, and every decision still open, one bullet each, with your recommended answer and its tradeoff. Flag any place where the roadmap or Jonny's idea conflicts with the code. Then stop and wait for his answers. If they open new decisions, ask again.

## 4. Write the DRAFT

Fill every section of the template, writing "None" where that's the answer.

- Every decision in §3, with a one-clause reason. Prefer the simplest design that does the job.
- These apply unless the spec says why not: data stays outside the repos (gitignored); regular season only; walk-forward / as-of for anything computed from history; existing behavior stays the default behind a flag until a backtest says otherwise; randomness is seeded and the seed recorded.
- §5: signatures, DDL, and exact config or file text. No implementation code.
- §7: every line machine-checkable (a test name and what it asserts, a command and its expected output, a SQL query and its result). No "works correctly".
- §2: only the files the coding session needs.
- §10: the status row, and which PR is last if the spec takes several PRs in one repo.
- Anything you can't resolve goes in §9, not into a guess.
- Status: `DRAFT <date>`.

Where it goes:
- **Local Claude Code:** `C:\Users\jrank\Dev\specs\<ID>-<slug>-spec.md`.
- **Cloud Claude Code** (`CLAUDE_CODE_REMOTE=true`): `Dev\specs` isn't reachable. Send the spec as a file and say it needs saving there.
- **The claude.ai Project:** write it to the Project as `claude/<ID>-<slug>-spec.md`. Jonny copies it to `Dev\specs` once it's locked.

Then summarise briefly: the §9 questions, and the §3 decisions Jonny is most likely to disagree with.

## 5. Revise and lock

Apply Jonny's answers until §9 is empty. Lock only when he says so: set Status to `LOCKED <date>`. Any change after locking adds a dated entry to the Revisions row saying what changed and which sections. When it's locked, say: `/jship <ID>` implements it.
