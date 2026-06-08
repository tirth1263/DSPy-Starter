from __future__ import annotations

import argparse
from collections.abc import Sequence

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .agent import answer_question
from .settings import AgentSettings, load_settings

console = Console()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dspy-starter",
        description="Ask a Nebius-powered DSPy ReAct agent a question.",
    )
    parser.add_argument("-q", "--question", help="Question to ask the agent.")
    parser.add_argument(
        "--show-trajectory",
        action="store_true",
        help="Print the ReAct thought/tool/observation trajectory.",
    )
    parser.add_argument(
        "--max-iters",
        type=int,
        help="Override the maximum ReAct tool-use iterations for this run.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    question = args.question or console.input("[bold cyan]Ask the agent:[/] ").strip()
    if not question:
        console.print("[red]Please provide a question.[/]")
        return 1

    try:
        settings = load_settings()
    except RuntimeError as exc:
        console.print(Panel(str(exc), title="Configuration Needed", border_style="yellow"))
        return 2

    if args.max_iters is not None:
        settings = _with_max_iters(settings, args.max_iters)

    with console.status("[bold cyan]Reasoning with DSPy ReAct...[/]", spinner="dots"):
        result = answer_question(question, settings)

    console.print(Panel(str(result.answer), title="Answer", border_style="cyan"))

    if args.show_trajectory and getattr(result, "trajectory", None):
        _print_trajectory(result.trajectory)

    return 0


def _with_max_iters(settings: AgentSettings, max_iters: int) -> AgentSettings:
    return AgentSettings(
        nebius_api_key=settings.nebius_api_key,
        api_base=settings.api_base,
        model=settings.model,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        max_iters=max_iters,
    )


def _print_trajectory(trajectory: dict[str, object]) -> None:
    table = Table(title="ReAct Trajectory", show_lines=True)
    table.add_column("Step", style="bold")
    table.add_column("Value")

    for key, value in trajectory.items():
        table.add_row(str(key), str(value))

    console.print(table)

