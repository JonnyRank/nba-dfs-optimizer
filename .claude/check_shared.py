# Managed by nba-dfs-devkit — edit there, then run sync.py
"""Verify this repo's copies of the nba-dfs-devkit shared files.

Reads `.shared-manifest.json` at the repo root and checks every listed file
against its recorded sha256. For `.gitignore`, only the block between the
`# >>> shared` / `# <<< shared` markers is compared; the rest of the file
belongs to the repo.

Hashes ignore CRLF vs LF, so a checkout's line-ending conversion never counts
as an edit.

In a git work tree it also checks that every shared hook
(`.claude/hooks/*.sh`) is tracked at git mode 100755; a hook committed as
100644 would pass the content check and then never run. Outside a git work
tree that check is skipped with a note.

Exit codes: 0 = all match, 1 = a file was changed, removed, a hook isn't
executable in git, or the manifest is missing or unreadable. Run by CI (`ci.yml`) and imported by the devkit's `sync.py`, so the
two always hash the same way.

Usage: python .claude/check_shared.py [--root <repo>]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

MANIFEST = ".shared-manifest.json"
GITIGNORE = ".gitignore"
BLOCK_START = "# >>> shared"
BLOCK_END = "# <<< shared"
FIX = "edit it in nba-dfs-devkit and run sync.py"
HOOK_DIR = ".claude/hooks/"
HOOK_MODE = "100755"
SKIPPED_MODES = "hook modes not checked (not a git work tree)"


def digest(data: bytes) -> str:
    """sha256 of `data` with CRLF normalised to LF."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def gitignore_block(text: str) -> str | None:
    """The managed block of a .gitignore, markers included, or None if absent."""
    lines = text.replace("\r\n", "\n").split("\n")
    try:
        start = lines.index(BLOCK_START)
        end = lines.index(BLOCK_END, start)
    except ValueError:
        return None
    return "\n".join(lines[start : end + 1]) + "\n"


def file_digest(root: Path, rel: str) -> str | None:
    """Digest of a shared file as the manifest records it, or None if missing."""
    path = root / rel
    if not path.is_file():
        return None
    if rel == GITIGNORE:
        block = gitignore_block(path.read_text(encoding="utf-8"))
        return None if block is None else digest(block.encode("utf-8"))
    return digest(path.read_bytes())


def _git(root: Path, *args: str) -> subprocess.CompletedProcess | None:
    """Run git in `root`; None if the git binary is missing."""
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    except FileNotFoundError:
        return None


def hook_mode_problems(root: Path, rels: Iterable[str]) -> list[str] | None:
    """Problem lines for shared hooks not at git mode 100755.
    None if root isn't a git work tree (modes not checked)."""
    inside = _git(root, "rev-parse", "--is-inside-work-tree")
    if inside is None or inside.returncode != 0 or inside.stdout.strip() != "true":
        return None
    problems = []
    for rel in sorted(rels):
        if not (rel.startswith(HOOK_DIR) and rel.endswith(".sh")):
            continue
        listed = _git(root, "ls-files", "-s", "--", rel)
        mode = listed.stdout.split()[0] if listed and listed.returncode == 0 and listed.stdout.strip() else None
        if mode is None:
            if (root / rel).is_file():  # a missing file is already reported by the content check
                problems.append(f"shared hook not tracked by git: {rel}")
        elif mode != HOOK_MODE:
            problems.append(
                f"shared hook not executable in git: {rel}: "
                f"run sync.py from nba-dfs-devkit (or git update-index --chmod=+x {rel})"
            )
    return problems


def load_manifest(root: Path) -> tuple[dict | None, str | None]:
    """(manifest, None) on success; (None, problem line) if missing or unreadable."""
    path = root / MANIFEST
    if not path.is_file():
        return None, f"{MANIFEST} missing: run sync.py from nba-dfs-devkit"
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        reason = f"invalid JSON: {exc}" if isinstance(exc, ValueError) else str(exc)
        return None, f"{MANIFEST} unreadable ({reason}): run sync.py from nba-dfs-devkit"
    if not isinstance(manifest, dict):
        reason = "top level is not an object"
    elif not isinstance(manifest.get("files"), dict):
        reason = "'files' missing or not an object"
    else:
        return manifest, None
    return None, f"{MANIFEST} unreadable ({reason}): run sync.py from nba-dfs-devkit"


def _content_problems(root: Path, files: dict) -> list[str]:
    problems = []
    for rel, expected in sorted(files.items()):
        actual = file_digest(root, rel)
        if actual is None and rel == GITIGNORE and (root / rel).is_file():
            problems.append(f"shared block missing from {rel}: restore it by running sync.py from nba-dfs-devkit")
        elif actual is None:
            problems.append(f"shared file missing: {rel}: restore it by running sync.py from nba-dfs-devkit")
        elif actual != expected:
            problems.append(f"shared file changed: {rel}: {FIX}")
    return problems


def check(root: Path) -> list[str]:
    """Return one problem line per mismatched shared file or hook mode (empty = clean)."""
    manifest, problem = load_manifest(root)
    if manifest is None:
        return [problem]
    problems = _content_problems(root, manifest["files"])
    problems += hook_mode_problems(root, manifest["files"]) or []
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="repo root (default: the repo this script sits in)",
    )
    args = parser.parse_args(argv)
    manifest, problem = load_manifest(args.root)
    if manifest is None:
        print(problem)
        return 1
    problems = _content_problems(args.root, manifest["files"])
    modes = hook_mode_problems(args.root, manifest["files"])
    if modes is None:
        print(SKIPPED_MODES)
    else:
        problems += modes
    for line in problems:
        print(line)
    if problems:
        return 1
    commit = manifest.get("devkit_commit")
    sha = commit[:7] if isinstance(commit, str) and commit else "?"
    print(f"shared files OK ({len(manifest['files'])} files, devkit {sha})")
    return 0

if __name__ == "__main__":
    sys.exit(main())
