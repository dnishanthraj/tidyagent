"""Command-line entry point: tidyagent clean / rerun / eval."""

from pathlib import Path

import typer
from rich.console import Console

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


@app.command()
def clean(
    csv_path: Path = typer.Argument(..., help="Path to the messy CSV to clean."),
    goal: str = typer.Option(..., "--goal", help="Plain-English description of the target table."),
    budget_usd: float = typer.Option(0.50, "--budget-usd", help="Max LLM spend before giving up."),
) -> None:
    """Clean a CSV: profile, infer schema, generate + sandbox + validate a pandas script."""
    console.print("[yellow]tidyagent clean is not implemented yet.[/yellow]")
    raise typer.Exit(code=1)


@app.command()
def rerun(
    run_dir: Path = typer.Argument(..., help="A previous run directory, e.g. runs/2026-07-18_txn/"),
    csv_path: Path = typer.Argument(..., help="The new file to run the stored script against."),
) -> None:
    """Rerun a stored script + schema against a new file. Zero LLM calls."""
    console.print("[yellow]tidyagent rerun is not implemented yet.[/yellow]")
    raise typer.Exit(code=1)


@app.command(name="eval")
def eval_cmd() -> None:
    """Run every case in evals/cases against the eval harness and print the scoreboard."""
    console.print("[yellow]tidyagent eval is not implemented yet.[/yellow]")
    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
