"""Groq LLM integration for commit message generation."""

import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """\
You are an expert software engineer that writes concise, meaningful git commit messages.
You MUST follow the Conventional Commits specification exactly:

  <type>(<optional scope>): <short description>

Allowed types: feat, fix, docs, refactor, test, chore, style, perf, ci, build

Rules:
- Use the imperative mood ("add", not "added" or "adds")
- Do not end the subject line with a period
- Keep the subject line under 72 characters
- If the diff contains multiple logical changes, pick the most significant type
- Output ONLY the commit message — no explanation, no markdown, no quotes
"""

USER_TEMPLATE = """\
Generate a single Conventional Commits message for the following git diff:

{diff}
"""


class LLMError(Exception):
    pass


def generate_commit_message(diff: str) -> str:
    """Send `diff` to Groq and return a Conventional Commits message."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise LLMError(
            "GROQ_API_KEY is not set. Add it to your .env file or environment."
        )

    client = Groq(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": USER_TEMPLATE.format(diff=diff)},
            ],
            temperature=0.2,
            max_tokens=128,
        )
    except Exception as exc:
        raise LLMError(f"Groq API request failed: {exc}") from exc

    message = response.choices[0].message.content.strip()
    if not message:
        raise LLMError("Groq returned an empty response.")
    return message
