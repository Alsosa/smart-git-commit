# smart-git-commit

An AI-powered CLI that reads your `git diff`, calls **Groq's LLaMA 3.3 70B** model, and generates a [Conventional Commits](https://www.conventionalcommits.org/) message — then commits with one keypress.

---

## Features

- Reads both staged and unstaged diffs automatically
- Generates Conventional Commits messages (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`, …)
- Interactive confirmation before any commit is made
- `--dry-run` flag to preview without committing
- `--staged-only` flag to restrict the diff to staged changes
- Clean, coloured terminal output via [Rich](https://rich.readthedocs.io/)

---

## Requirements

- Python 3.9+
- A [Groq API key](https://console.groq.com/) (free tier available)
- A git repository to work in

---

## Installation

```bash
# 1. Clone / enter the project
cd smart-git-commit

# 2. Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install in editable mode (includes all dependencies)
pip install -e .

# 4. Add your Groq API key
cp .env.example .env
# then edit .env and paste your key:
#   GROQ_API_KEY=gsk_...
```

---

## Configuration

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | Yes | Your Groq API key |

The key is read from `.env` (via `python-dotenv`) or from the shell environment.

---

## Usage

```
Usage: smart-git-commit [OPTIONS]

  Generate a Conventional Commits message for your current changes and commit.

Options:
  -n, --dry-run      Generate and display the message without committing.
  -s, --staged-only  Only include staged changes in the diff sent to the LLM.
  --help             Show this message and exit.
```

### Basic workflow

```bash
# Stage some changes
git add src/auth.py

# Let the AI write the commit message and confirm
smart-git-commit
```

### Preview only (no commit)

```bash
smart-git-commit --dry-run
```

### Only consider staged files

```bash
git add README.md
smart-git-commit --staged-only
```

---

## Demo

```
$ git add src/auth.py
$ smart-git-commit

Collecting git diff…
Asking Groq to generate a commit message…

╭──────────────── Suggested commit message ─────────────────╮
│                                                            │
│  feat(auth): add JWT refresh token validation             │
│                                                            │
╰────────────────────────────────────────────────────────────╯

Commit with this message? [Y/n]: y
Committed!
[main 3f9a1c2] feat(auth): add JWT refresh token validation
 1 file changed, 42 insertions(+), 3 deletions(-)
```

```
$ smart-git-commit --dry-run

Collecting git diff…
Asking Groq to generate a commit message…

╭──────────────── Suggested commit message ─────────────────╮
│                                                            │
│  docs: update README with installation instructions       │
│                                                            │
╰────────────────────────────────────────────────────────────╯

--dry-run: skipping commit.
```

---

## Running Tests

```bash
pip install -e ".[dev]"
pytest -v
```

Expected output:

```
tests/test_git.py::TestGitDiff::test_combined_staged_only      PASSED
tests/test_git.py::TestGitDiff::test_combined_unstaged_only    PASSED
tests/test_git.py::TestGitDiff::test_combined_both             PASSED
tests/test_git.py::TestGitDiff::test_is_empty_true             PASSED
tests/test_git.py::TestGitDiff::test_is_empty_false            PASSED
tests/test_git.py::TestGetDiff::test_returns_staged_and_unstaged  PASSED
tests/test_git.py::TestGetDiff::test_raises_on_git_error       PASSED
tests/test_git.py::TestRunCommit::test_returns_stdout_on_success  PASSED
tests/test_git.py::TestRunCommit::test_raises_git_error_on_failure  PASSED
tests/test_llm.py::TestGenerateCommitMessage::test_returns_message  PASSED
tests/test_llm.py::TestGenerateCommitMessage::test_raises_when_no_api_key  PASSED
tests/test_llm.py::TestGenerateCommitMessage::test_raises_on_empty_response  PASSED
tests/test_llm.py::TestGenerateCommitMessage::test_raises_on_api_error  PASSED
tests/test_cli.py::TestMainCommand::test_dry_run_shows_message_no_commit  PASSED
tests/test_cli.py::TestMainCommand::test_confirms_and_commits  PASSED
tests/test_cli.py::TestMainCommand::test_abort_on_rejection    PASSED
tests/test_cli.py::TestMainCommand::test_exits_cleanly_when_nothing_to_commit  PASSED
tests/test_cli.py::TestMainCommand::test_exits_1_on_git_error  PASSED
tests/test_cli.py::TestMainCommand::test_exits_1_on_llm_error  PASSED
```

---

## Project Structure

```
smart-git-commit/
├── smart_git_commit/
│   ├── __init__.py     # package version
│   ├── cli.py          # Typer CLI entry-point
│   ├── git.py          # subprocess helpers (diff + commit)
│   └── llm.py          # Groq SDK integration
├── tests/
│   ├── test_git.py
│   ├── test_llm.py
│   └── test_cli.py
├── .env                # your secrets (gitignored)
├── .env.example        # template
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## Model

| Setting | Value |
|---|---|
| Provider | [Groq](https://groq.com/) |
| Model | `llama-3.3-70b-versatile` |
| Temperature | 0.2 (deterministic, focused) |
| Max tokens | 128 (commit messages are short) |

---

## License

MIT
"# test" 
