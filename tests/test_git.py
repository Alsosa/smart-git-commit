"""Tests for smart_git_commit.git."""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from smart_git_commit.git import GitDiff, GitError, get_diff, run_commit


# ── GitDiff dataclass ─────────────────────────────────────────────────────────

class TestGitDiff:
    def test_combined_staged_only(self):
        d = GitDiff(staged="diff --git a/foo", unstaged="")
        assert "STAGED CHANGES" in d.combined
        assert "UNSTAGED" not in d.combined

    def test_combined_unstaged_only(self):
        d = GitDiff(staged="", unstaged="diff --git a/bar")
        assert "UNSTAGED CHANGES" in d.combined
        assert "# STAGED CHANGES" not in d.combined

    def test_combined_both(self):
        d = GitDiff(staged="staged", unstaged="unstaged")
        assert "STAGED CHANGES" in d.combined
        assert "UNSTAGED CHANGES" in d.combined

    def test_is_empty_true(self):
        assert GitDiff(staged="", unstaged="").is_empty

    def test_is_empty_false(self):
        assert not GitDiff(staged="x", unstaged="").is_empty


# ── get_diff ──────────────────────────────────────────────────────────────────

def _make_result(stdout="", returncode=0, stderr=""):
    r = MagicMock()
    r.stdout = stdout
    r.stderr = stderr
    r.returncode = returncode
    return r


class TestGetDiff:
    @patch("smart_git_commit.git.subprocess.run")
    def test_returns_staged_and_unstaged(self, mock_run):
        mock_run.side_effect = [
            _make_result("staged diff"),
            _make_result("unstaged diff"),
        ]
        diff = get_diff()
        assert diff.staged == "staged diff"
        assert diff.unstaged == "unstaged diff"

    @patch("smart_git_commit.git.subprocess.run")
    def test_raises_on_git_error(self, mock_run):
        mock_run.return_value = _make_result(returncode=128, stderr="not a git repo")
        with pytest.raises(GitError, match="not a git repo"):
            get_diff()


# ── run_commit ────────────────────────────────────────────────────────────────

class TestRunCommit:
    @patch("smart_git_commit.git.subprocess.run")
    def test_returns_stdout_on_success(self, mock_run):
        mock_run.return_value = _make_result("1 file changed")
        output = run_commit("feat: add widget")
        assert output == "1 file changed"
        mock_run.assert_called_once_with(
            ["git", "commit", "-m", "feat: add widget"],
            capture_output=True,
            text=True,
        )

    @patch("smart_git_commit.git.subprocess.run")
    def test_raises_git_error_on_failure(self, mock_run):
        mock_run.return_value = _make_result(returncode=1, stderr="nothing to commit")
        with pytest.raises(GitError):
            run_commit("chore: empty")
