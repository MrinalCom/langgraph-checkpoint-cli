from __future__ import annotations

from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.table import Table

from .db import list_threads, open_saver
from .diffing import diff_state
from .format import format_value

app = typer.Typer(
    name="langgraph-checkpoint",
    help=(
        "Browse LangGraph checkpoints from your terminal — list threads, walk state "
        "history, inspect and diff checkpoints. No code required."
    ),
    no_args_is_help=True,
)
console = Console()

DbOption = Annotated[
    str,
    typer.Option(
        "--db",
        envvar="LANGGRAPH_CHECKPOINT_DB",
        help="Checkpoint database: a sqlite path/URL, or a postgresql:// URL.",
    ),
]


@app.command()
def threads(db: DbOption) -> None:
    """List every thread the checkpointer has state for."""
    with open_saver(db) as saver:
        entries = list_threads(saver)

    if not entries:
        console.print("[dim]No threads found.[/dim]")
        raise typer.Exit()

    table = Table(title=f"threads ({len(entries)})")
    table.add_column("thread_id", style="cyan")
    table.add_column("checkpoints", justify="right")
    table.add_column("last step", justify="right")
    table.add_column("last updated")
    for thread_id, info in sorted(entries.items(), key=lambda kv: kv[1]["latest_ts"] or "", reverse=True):
        table.add_row(thread_id, str(info["count"]), str(info["latest_step"]), str(info["latest_ts"]))
    console.print(table)


@app.command()
def history(
    thread_id: Annotated[str, typer.Argument(help="Thread to show checkpoint history for.")],
    db: DbOption,
    limit: Annotated[Optional[int], typer.Option(help="Max checkpoints to show.")] = None,
) -> None:
    """List checkpoints for one thread, newest first."""
    with open_saver(db) as saver:
        config = {"configurable": {"thread_id": thread_id}}
        tuples = list(saver.list(config, limit=limit))

    if not tuples:
        console.print(f"[dim]No checkpoints found for thread {thread_id!r}.[/dim]")
        raise typer.Exit()

    table = Table(title=f"history · {thread_id} ({len(tuples)})")
    table.add_column("checkpoint_id", style="cyan")
    table.add_column("step", justify="right")
    table.add_column("source")
    table.add_column("ts")
    for tup in tuples:
        meta = tup.metadata or {}
        table.add_row(
            tup.checkpoint["id"],
            str(meta.get("step", "")),
            str(meta.get("source", "")),
            str(tup.checkpoint.get("ts", "")),
        )
    console.print(table)


@app.command()
def show(
    thread_id: Annotated[str, typer.Argument(help="Thread to inspect.")],
    db: DbOption,
    checkpoint: Annotated[
        Optional[str], typer.Option("--checkpoint", help="Checkpoint id. Defaults to the latest.")
    ] = None,
) -> None:
    """Pretty-print a checkpoint's state (channel values)."""
    config: dict = {"configurable": {"thread_id": thread_id}}
    if checkpoint:
        config["configurable"]["checkpoint_id"] = checkpoint

    with open_saver(db) as saver:
        tup = saver.get_tuple(config)

    if tup is None:
        console.print(f"[red]No checkpoint found for thread {thread_id!r}.[/red]")
        raise typer.Exit(code=1)

    step = (tup.metadata or {}).get("step")
    console.print(f"[bold cyan]{thread_id}[/bold cyan] [dim]· checkpoint {tup.checkpoint['id']} · step {step}[/dim]")
    values = tup.checkpoint.get("channel_values", {})
    if not values:
        console.print("  [dim](empty state)[/dim]")
        return
    for key in sorted(values):
        console.print(f"  [green]{key}[/green] {format_value(values[key])}")


@app.command()
def diff(
    thread_id: Annotated[str, typer.Argument(help="Thread to diff within.")],
    db: DbOption,
    from_: Annotated[
        Optional[str], typer.Option("--from", help="Older checkpoint id. Defaults to the target's parent.")
    ] = None,
    to: Annotated[
        Optional[str], typer.Option("--to", help="Newer checkpoint id. Defaults to the latest checkpoint.")
    ] = None,
) -> None:
    """Show what changed in state between two checkpoints (defaults to the last step)."""
    with open_saver(db) as saver:
        to_config: dict = {"configurable": {"thread_id": thread_id}}
        if to:
            to_config["configurable"]["checkpoint_id"] = to
        to_tuple = saver.get_tuple(to_config)
        if to_tuple is None:
            console.print(f"[red]No checkpoint found for thread {thread_id!r}.[/red]")
            raise typer.Exit(code=1)

        if from_:
            from_tuple = saver.get_tuple({"configurable": {"thread_id": thread_id, "checkpoint_id": from_}})
        elif to_tuple.parent_config:
            from_tuple = saver.get_tuple(to_tuple.parent_config)
        else:
            from_tuple = None

    before = from_tuple.checkpoint.get("channel_values", {}) if from_tuple else {}
    after = to_tuple.checkpoint.get("channel_values", {})
    changes = diff_state(before, after)

    from_label = from_tuple.checkpoint["id"] if from_tuple else "(none)"
    console.print(f"[dim]{from_label}[/dim] → [cyan]{to_tuple.checkpoint['id']}[/cyan]")

    if not changes:
        console.print("[dim](no change)[/dim]")
        return

    for change in changes:
        if change.kind == "added":
            console.print(f"  [green]+[/green] {change.key} [green]{format_value(change.after)}[/green]")
        elif change.kind == "removed":
            console.print(f"  [red]-[/red] {change.key}")
        else:
            console.print(
                f"  [yellow]~[/yellow] {change.key} "
                f"[dim]{format_value(change.before)}[/dim] → {format_value(change.after)}"
            )


def main() -> None:
    app()


if __name__ == "__main__":
    main()
