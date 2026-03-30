"""Main Typer CLI entry-point."""

from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from rich.text import Text

from .git import GitError, get_diff, run_commit
from .llm import LLMError, generate_commit_message

app = typer.Typer(
    name="smart-git-commit",
    help="AI-powered git commit message generator (Groq + Conventional Commits).",
    add_completion=False,
)

console = Console()
err_console = Console(stderr=True, style="bold red")


@app.command()
def main(
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            "-n",
            help="Generate and display the commit message without actually committing.",
        ),
    ] = False,
    staged_only: Annotated[
        bool,
        typer.Option(
            "--staged-only",
            "-s",
            help="Only include staged changes in the diff sent to the LLM.",
        ),
    ] = False,
) -> None:
    """Generate a Conventional Commits message for your current changes and commit."""

    # ── 1. Collect diff ──────────────────────────────────────────────────────
    console.print("[dim]Collecting git diff…[/dim]")
    try:
        diff = get_diff()
    except GitError as exc:
        err_console.print(f"Git error: {exc}")
        raise typer.Exit(1)

    if diff.is_empty:
        console.print("[yellow]Nothing to commit — working tree is clean.[/yellow]")
        raise typer.Exit(0)

    diff_text = diff.staged if staged_only else diff.combined

    if staged_only and not diff.staged:
        console.print("[yellow]No staged changes found. Stage files with `git add` first.[/yellow]")
        raise typer.Exit(0)

    # ── 2. Generate message ───────────────────────────────────────────────────
    console.print("[dim]Asking Groq to generate a commit message…[/dim]")
    try:
        message = generate_commit_message(diff_text)
    except LLMError as exc:
        err_console.print(f"LLM error: {exc}")
        raise typer.Exit(1)

    # ── 3. Show message ───────────────────────────────────────────────────────
    console.print()
    console.print(
        Panel(
            Text(message, style="bold green"),
            title="[bold]Suggested commit message[/bold]",
            border_style="green",
            padding=(1, 2),
        )
    )

    if dry_run:
        console.print("[dim]--dry-run: skipping commit.[/dim]")
        raise typer.Exit(0)

    # ── 4. Confirm and commit ─────────────────────────────────────────────────
    console.print()
    confirmed = Confirm.ask("Commit with this message?", default=True)

    if not confirmed:
        console.print("[yellow]Aborted. Nothing was committed.[/yellow]")
        raise typer.Exit(0)

    try:
        output = run_commit(message)
    except GitError as exc:
        err_console.print(f"Git error: {exc}")
        raise typer.Exit(1)

    console.print(f"[bold green]Committed![/bold green]\n{output}")
