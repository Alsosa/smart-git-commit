"""Tests for smart_git_commit.llm."""

from unittest.mock import MagicMock, patch

import pytest

from smart_git_commit.llm import LLMError, generate_commit_message


def _mock_groq_response(content: str):
    choice = MagicMock()
    choice.message.content = content
    response = MagicMock()
    response.choices = [choice]
    return response


class TestGenerateCommitMessage:
    @patch.dict("os.environ", {"GROQ_API_KEY": "test-key"})
    @patch("smart_git_commit.llm.Groq")
    def test_returns_message(self, mock_groq_cls):
        mock_client = MagicMock()
        mock_groq_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = _mock_groq_response(
            "feat: add login endpoint"
        )

        result = generate_commit_message("diff --git a/auth.py ...")
        assert result == "feat: add login endpoint"

    @patch.dict("os.environ", {"GROQ_API_KEY": ""})
    def test_raises_when_no_api_key(self):
        with pytest.raises(LLMError, match="GROQ_API_KEY"):
            generate_commit_message("some diff")

    @patch.dict("os.environ", {"GROQ_API_KEY": "test-key"})
    @patch("smart_git_commit.llm.Groq")
    def test_raises_on_empty_response(self, mock_groq_cls):
        mock_client = MagicMock()
        mock_groq_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = _mock_groq_response("  ")

        with pytest.raises(LLMError, match="empty response"):
            generate_commit_message("some diff")

    @patch.dict("os.environ", {"GROQ_API_KEY": "test-key"})
    @patch("smart_git_commit.llm.Groq")
    def test_raises_on_api_error(self, mock_groq_cls):
        mock_client = MagicMock()
        mock_groq_cls.return_value = mock_client
        mock_client.chat.completions.create.side_effect = Exception("connection error")

        with pytest.raises(LLMError, match="connection error"):
            generate_commit_message("some diff")
