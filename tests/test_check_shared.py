"""`.claude/check_shared.py` passes on the repo as synced and fails on a hand edit (R-1 §3.1, §7)."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHECKER = REPO / ".claude" / "check_shared.py"


def _copy_shared(dest: Path) -> dict:
    """Copy the manifest and every file it lists into `dest`; return the manifest."""
    manifest = json.loads((REPO / ".shared-manifest.json").read_text(encoding="utf-8"))
    shutil.copy2(REPO / ".shared-manifest.json", dest / ".shared-manifest.json")
    for rel in manifest["files"]:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, dest / rel)
    return manifest


def _check(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECKER), "--root", str(root)], capture_output=True, text=True
    )


def test_repo_as_synced_passes():
    result = _check(REPO)
    assert result.returncode == 0, result.stdout
    assert "shared files OK" in result.stdout


def test_hand_edit_fails_with_fix_message(tmp_path):
    _copy_shared(tmp_path)
    assert _check(tmp_path).returncode == 0

    with open(tmp_path / ".github/workflows/ci.yml", "a", encoding="utf-8") as f:
        f.write("# edited in place\n")
    result = _check(tmp_path)

    assert result.returncode == 1
    assert (
        "shared file changed: .github/workflows/ci.yml: "
        "edit it in nba-dfs-devkit and run sync.py" in result.stdout
    )


def test_gitignore_outside_shared_block_is_the_repos_own(tmp_path):
    _copy_shared(tmp_path)
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text(gitignore.read_text(encoding="utf-8") + "my-local-file.txt\n", encoding="utf-8")
    assert _check(tmp_path).returncode == 0

    text = gitignore.read_text(encoding="utf-8").replace("data/\n", "")
    gitignore.write_text(text, encoding="utf-8")
    result = _check(tmp_path)
    assert result.returncode == 1
    assert "shared file changed: .gitignore" in result.stdout


def test_crlf_checkout_is_not_an_edit(tmp_path):
    _copy_shared(tmp_path)
    workflow = tmp_path / ".claude/WORKFLOW.md"
    workflow.write_bytes(workflow.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert _check(tmp_path).returncode == 0


def test_deleted_shared_file_fails(tmp_path):
    _copy_shared(tmp_path)
    (tmp_path / ".claude/hooks/session-start.sh").unlink()
    result = _check(tmp_path)
    assert result.returncode == 1
    assert "shared file missing: .claude/hooks/session-start.sh" in result.stdout


def test_gitignore_without_shared_block_fails(tmp_path):
    _copy_shared(tmp_path)
    (tmp_path / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    result = _check(tmp_path)
    assert result.returncode == 1
    assert "shared block missing from .gitignore" in result.stdout
