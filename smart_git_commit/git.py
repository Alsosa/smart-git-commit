"""Git subprocess helpers: read diffs and run commits."""

import subprocess
from dataclasses import dataclass


class GitError(Exception):
    pass


@dataclass
class GitDiff:
    staged: str
    unstaged: str

    @property
    def combined(self) -> str:
        parts = []
        if self.staged:
            parts.append(f"# STAGED CHANGES\n{self.staged}")
        if self.unstaged:
            parts.append(f"# UNSTAGED CHANGES\n{self.unstaged}")
        return "\n\n".join(parts)

    @property
    def is_empty(self) -> bool:
        return not self.staged and not self.unstaged


def _run(args: list[str]) -> str:
    result = subprocess.run(
        args,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise GitError(result.stderr.strip() or f"git command failed: {' '.join(args)}")
    return result.stdout.strip()


def get_diff() -> GitDiff:
    """Return staged and unstaged diffs for the current repository."""
    try:
        staged = _run(["git", "diff", "--cached"])
        unstaged = _run(["git", "diff"])
    except GitError as exc:
        raise GitError(f"Could not read git diff: {exc}") from exc
    return GitDiff(staged=staged, unstaged=unstaged)


def run_commit(message: str) -> str:
    """Run `git commit -m <message>` and return stdout."""
    try:
        return _run(["git", "commit", "-m", message])
    except GitError as exc:
        raise GitError(f"git commit failed: {exc}") from exc
