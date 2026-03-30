"""Integration-style tests for the Typer CLI."""

from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from smart_git_commit.cli import app
from smart_git_commit.git import GitDiff, GitError
from smart_git_commit.llm import LLMError

runner = CliRunner()

SAMPLE_DIFF = GitDiff(staged="diff --git a/main.py", unstaged="")
SAMPLE_MSG = "feat: add main entry point"


class TestMainCommand:
    @patch("smart_git_commit.cli.run_commit")
    @patch("smart_git_commit.cli.generate_commit_message", return_value=SAMPLE_MSG)
    @patch("smart_git_commit.cli.get_diff", return_value=SAMPLE_DIFF)
    def test_dry_run_shows_message_no_commit(self, mock_diff, mock_gen, mock_commit):
        result = runner.invoke(app, ["--dry-run"])
        assert result.exit_code == 0
        assert SAMPLE_MSG in result.output
        mock_commit.assert_not_called()

    @patch("smart_git_commit.cli.run_commit", return_value="1 file changed")
    @patch("smart_git_commit.cli.generate_commit_message", return_value=SAMPLE_MSG)
    @patch("smart_git_commit.cli.get_diff", return_value=SAMPLE_DIFF)
    def test_confirms_and_commits(self, mock_diff, mock_gen, mock_commit):
        # Simulate user typing "y"
        result = runner.invoke(app, input="y\n")
        assert result.exit_code == 0
        mock_commit.assert_called_once_with(SAMPLE_MSG)
        assert "Committed" in result.output

    @patch("smart_git_commit.cli.run_commit")
    @patch("smart_git_commit.cli.generate_commit_message", return_value=SAMPLE_MSG)
    @patch("smart_git_commit.cli.get_diff", return_value=SAMPLE_DIFF)
    def test_abort_on_rejection(self, mock_diff, mock_gen, mock_commit):
        result = runner.invoke(app, input="n\n")
        assert result.exit_code == 0
        assert "Aborted" in result.output
        mock_commit.assert_not_called()

    @patch("smart_git_commit.cli.get_diff", return_value=GitDiff(staged="", unstaged=""))
    def test_exits_cleanly_when_nothing_to_commit(self, mock_diff):
        result = runner.invoke(app)
        assert result.exit_code == 0
        assert "Nothing to commit" in result.output

    @patch("smart_git_commit.cli.get_diff", side_effect=GitError("not a repo"))
    def test_exits_1_on_git_error(self, mock_diff):
        result = runner.invoke(app)
        assert result.exit_code == 1

    @patch("smart_git_commit.cli.generate_commit_message", side_effect=LLMError("no key"))
    @patch("smart_git_commit.cli.get_diff", return_value=SAMPLE_DIFF)
    def test_exits_1_on_llm_error(self, mock_diff, mock_gen):
        result = runner.invoke(app)
        assert result.exit_code == 1
