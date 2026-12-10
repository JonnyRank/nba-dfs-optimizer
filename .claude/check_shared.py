# Managed by nba-dfs-devkit — edit there, then run sync.py
"""Verify this repo's copies of the nba-dfs-devkit shared files.

Reads `.shared-manifest.json` at the repo root and checks every listed file
against its recorded sha256. For `.gitignore`, only the block between the
`# >>> shared` / `# <<< shared` markers is compared; the rest of the file
belongs to the repo.

Hashes ignore CRLF vs LF, so a checkout's line-ending conversion never counts
as an edit.

Exit codes: 0 = all match, 1 = a file was changed, removed or the manifest is
missing. Run by CI (`ci.yml`) and imported by the devkit's `sync.py`, so the
two always hash the same way.

Usage: python .claude/check_shared.py [--root <repo>]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

MANIFEST = ".shared-manifest.json"
GITIGNORE = ".gitignore"
BLOCK_START = "# >>> shared"
BLOCK_END = "# <<< shared"
FIX = "edit it in nba-dfs-devkit and run sync.py"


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


def check(root: Path) -> list[str]:
    """Return one problem line per mismatched shared file (empty = clean)."""
    manifest_path = root / MANIFEST
    if not manifest_path.is_file():
        return [f"{MANIFEST} missing: run sync.py from nba-dfs-devkit"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    problems = []
    for rel, expected in sorted(manifest["files"].items()):
        actual = file_digest(root, rel)
        if actual is None and rel == GITIGNORE and (root / rel).is_file():
            problems.append(f"shared block missing from {rel}: restore it by running sync.py from nba-dfs-devkit")
        elif actual is None:
            problems.append(f"shared file missing: {rel}: restore it by running sync.py from nba-dfs-devkit")
        elif actual != expected:
            problems.append(f"shared file changed: {rel}: {FIX}")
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
    problems = check(args.root)
    for line in problems:
        print(line)
    if problems:
        return 1
    manifest = json.loads((args.root / MANIFEST).read_text(encoding="utf-8"))
    print(f"shared files OK ({len(manifest['files'])} files, devkit {manifest['devkit_commit'][:7]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
