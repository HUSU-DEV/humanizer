#!/usr/bin/env python3
import sys
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()


def print_analysis(analysis: dict, label: str = "Analysis"):
    table = Table(box=box.SIMPLE, show_header=False)
    table.add_column("Key", style="dim")
    table.add_column("Value")

    stats = analysis["sentence_stats"]
    table.add_row("Words", str(analysis["word_count"]))
    table.add_row("Sentences", str(stats["count"]))
    table.add_row("Avg sentence len", str(stats["avg_len"]))
    table.add_row("Burstiness", str(stats["burstiness"]))
    table.add_row("Min/Max sentence", f"{stats['min_len']} / {stats['max_len']} words")

    ai_tell_str = ", ".join(analysis["ai_tells"]) if analysis["ai_tells"] else "none"
    table.add_row("AI tells", ai_tell_str)

    likelihood = analysis["ai_likelihood"]
    color = "green" if likelihood < 0.3 else "yellow" if likelihood < 0.6 else "red"
    table.add_row("AI likelihood", f"[{color}]{likelihood}[/{color}]")

    console.print(Panel(table, title=label, border_style="dim"))


@click.group()
def cli():
    pass


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("--output", "-o", default=None, help="Output file (default: print to stdout)")
@click.option("--mode", "-m", type=click.Choice(["multi", "iter"]), default="multi", help="multi=3-stage, iter=iterative feedback")
@click.option("--verbose", "-v", is_flag=True, help="Show per-stage analysis")
@click.option("--local-score", "-l", is_flag=True, help="Use local GPT-2 scorer (slower, needs GPU)")
def humanize(input_file, output, mode, verbose, local_score):
    """Humanize text from INPUT_FILE."""
    with open(input_file, "r", encoding="utf-8") as f:
        text = f.read().strip()

    if not text:
        console.print("[red]Input file is empty[/red]")
        sys.exit(1)

    console.print(f"[dim]Input: {len(text.split())} words, mode={mode}[/dim]")

    from humanizer import humanize_multistage, humanize_iterative

    with console.status("[bold green]Humanizing..."):
        if mode == "multi":
            result = humanize_multistage(text, verbose=verbose)
        else:
            result = humanize_iterative(text, verbose=verbose, use_local_scorer=local_score)

    print_analysis(result["analysis"], label="Output Analysis")

    if result.get("local_score"):
        ls = result["local_score"]
        console.print(f"[dim]GPT-2 perplexity: {ls['perplexity']} | burstiness: {ls['burstiness']} | human score: {ls['human_score']}[/dim]")

    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(result["text"])
        console.print(f"[green]Saved to {output}[/green]")
    else:
        console.print(Panel(result["text"], title="Humanized Output", border_style="green"))


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
def analyze(input_file):
    """Analyze text for AI likelihood without rewriting."""
    from analyzer import analyze as do_analyze

    with open(input_file, "r", encoding="utf-8") as f:
        text = f.read().strip()

    result = do_analyze(text)
    print_analysis(result, label="Analysis")


@cli.command()
def interactive():
    """Paste text interactively, get humanized output."""
    console.print("[dim]Paste text, then press Enter twice:[/dim]")
    lines = []
    try:
        while True:
            line = input()
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
    except EOFError:
        pass

    text = "\n".join(lines).strip()
    if not text:
        console.print("[red]No input[/red]")
        return

    from humanizer import humanize_multistage

    with console.status("[bold green]Humanizing..."):
        result = humanize_multistage(text, verbose=True)

    print_analysis(result["analysis"], label="Output Analysis")
    console.print(Panel(result["text"], title="Humanized Output", border_style="green"))


if __name__ == "__main__":
    cli()
