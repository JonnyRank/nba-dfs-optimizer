"""`.claude/check_shared.py` passes on the repo as synced and fails on a hand edit (R-1 §3.1, §7),
on a hook not at git mode 100755, and on a malformed manifest (R-2 §3.2, §3.4). The shared
settings allow merges without a prompt but deny auto/admin merges, and the workflow skills are
user-invoked only (R-3 §3.10)."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHECKER = REPO / ".claude" / "check_shared.py"
HOOK = ".claude/hooks/session-start.sh"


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


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def _git_repo(root: Path, *, add_hooks: bool = True) -> None:
    """`git init` root and stage the shared files (the hooks only if add_hooks)."""
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    if not add_hooks:
        _git(root, "rm", "-q", "--cached", "-r", ".claude/hooks")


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


def test_hook_mode_100644_fails(tmp_path):
    _copy_shared(tmp_path)
    _git_repo(tmp_path)
    _git(tmp_path, "update-index", "--chmod=+x", ".claude/hooks/pr-review-posture.sh")
    _git(tmp_path, "update-index", "--chmod=-x", HOOK)
    result = _check(tmp_path)
    assert result.returncode == 1
    assert f"shared hook not executable in git: {HOOK}" in result.stdout


def test_hook_mode_100755_passes(tmp_path):
    _copy_shared(tmp_path)
    _git_repo(tmp_path)
    _git(tmp_path, "update-index", "--chmod=+x", ".claude/hooks/pr-review-posture.sh", HOOK)
    result = _check(tmp_path)
    assert result.returncode == 0, result.stdout
    assert "hook modes not checked" not in result.stdout


def test_untracked_hook_fails(tmp_path):
    _copy_shared(tmp_path)
    _git_repo(tmp_path, add_hooks=False)
    result = _check(tmp_path)
    assert result.returncode == 1
    assert "shared hook not tracked by git" in result.stdout


def test_not_a_git_tree_skips_mode_check(tmp_path):
    _copy_shared(tmp_path)
    result = _check(tmp_path)
    assert result.returncode == 0, result.stdout
    assert "hook modes not checked" in result.stdout


def test_malformed_manifest_is_one_line(tmp_path):
    _copy_shared(tmp_path)
    (tmp_path / ".shared-manifest.json").write_text("{", encoding="utf-8")
    result = _check(tmp_path)
    assert result.returncode == 1
    assert ".shared-manifest.json unreadable" in result.stdout
    assert len(result.stdout.strip().splitlines()) == 1
    assert "Traceback" not in result.stderr


def test_worktreeinclude_lists_local_settings():
    lines = (REPO / ".worktreeinclude").read_text(encoding="utf-8").splitlines()
    assert ".claude/settings.local.json" in lines


MERGE_DENY = [
    "Bash(gh pr merge *--auto*)",
    "Bash(gh pr merge *--admin*)",
    "Bash(gh api graphql*enablePullRequestAutoMerge*)",
    "PowerShell(gh pr merge *--auto*)",
    "PowerShell(gh pr merge *--admin*)",
    "PowerShell(gh api graphql*enablePullRequestAutoMerge*)",
]


def test_merge_allowed_without_prompt_but_never_auto():
    settings = json.loads((REPO / ".claude/settings.json").read_text(encoding="utf-8"))
    permissions = settings["permissions"]
    assert "ask" not in permissions
    assert "Bash(gh pr merge *)" in permissions["allow"]
    assert "PowerShell(gh pr merge *)" in permissions["allow"]
    assert permissions["deny"] == MERGE_DENY


def _front_matter(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "---", path
    return lines[1 : lines.index("---", 1)]


def test_workflow_skills_are_user_invoked_only():
    for skill in ("jship", "jspec"):
        front_matter = _front_matter(REPO / ".claude/skills" / skill / "SKILL.md")
        assert "disable-model-invocation: true" in front_matter, skill
