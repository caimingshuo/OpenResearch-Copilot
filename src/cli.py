"""OpenResearch Copilot - Command Line Interface"""

import os
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from .core.copilot import OpenResearchCopilot
from .core.models import Paper


app = typer.Typer(
    name="orc",
    help="OpenResearch Copilot - Human-in-the-loop research assistant",
    no_args_is_help=True,
)
console = Console()

# Global copilot instance
copilot: Optional[OpenResearchCopilot] = None


def get_copilot() -> OpenResearchCopilot:
    """Get or create copilot instance"""
    global copilot
    if copilot is None:
        config_path = os.getenv("ORC_CONFIG", "config.yaml")
        copilot = OpenResearchCopilot(config_path if Path(config_path).exists() else None)
    return copilot


@app.command()
def load(
    source: str = typer.Argument(..., help="arXiv URL/ID or PDF path"),
):
    """Load a paper from arXiv or PDF"""
    c = get_copilot()
    
    try:
        paper = c.load_paper(source)
        console.print(f"\n[green]✓[/green] Loaded paper: [bold]{paper.title}[/bold]")
        console.print(f"   Authors: {', '.join(a.name for a in paper.authors[:3])}{'...' if len(paper.authors) > 3 else ''}")
        console.print(f"   URL: {paper.url}")
        if paper.code_url:
            console.print(f"   Code: {paper.code_url}")
    except Exception as e:
        console.print(f"[red]✗[/red] Error loading paper: {e}")
        raise typer.Exit(1)


@app.command()
def analyze(
    source: str = typer.Argument(..., help="arXiv URL/ID or paper ID from memory"),
    focus: str = typer.Option("methodology,experiments", help="Focus areas (comma-separated)"),
    interactive: bool = typer.Option(True, help="Enable interactive mode"),
):
    """Analyze a paper"""
    c = get_copilot()
    
    # Parse focus areas
    focus_areas = [f.strip() for f in focus.split(",")]
    
    try:
        # Try to load the paper
        paper = c.load_paper(source)
        
        # Run analysis
        result = c.analyze(paper, focus=focus_areas, interactive=interactive)
        
        # Display summary
        console.print("\n" + "=" * 60)
        console.print("[bold green]Analysis Complete[/bold green]")
        console.print("=" * 60)
        console.print(f"\n[bold]Summary:[/bold]\n{result.summary}")
        
        if result.key_contributions:
            console.print(f"\n[bold]Key Contributions:[/bold]")
            for contrib in result.key_contributions:
                console.print(f"  • {contrib}")
        
        if result.methodology:
            console.print(f"\n[bold]Approach:[/bold] {result.methodology.approach[:200]}...")
        
        console.print(f"\n[dim]Full analysis stored in memory (ID: {result.paper.id})[/dim]")
        
    except Exception as e:
        console.print(f"[red]✗[/red] Error analyzing paper: {e}")
        raise typer.Exit(1)


@app.command()
def related(
    source: str = typer.Argument(..., help="arXiv URL/ID or paper ID"),
    max_results: int = typer.Option(10, help="Maximum number of results"),
):
    """Find related papers"""
    c = get_copilot()
    
    try:
        paper = c.load_paper(source)
        related_papers = c.find_related(paper, max_results=max_results)
        
        if not related_papers:
            console.print("[yellow]No related papers found[/yellow]")
            return
        
        table = Table(title=f"Related Papers for: {paper.title}")
        table.add_column("Title", style="cyan")
        table.add_column("Authors", style="green")
        table.add_column("Relevance", justify="right")
        
        for rp in related_papers:
            table.add_row(
                rp.paper.title[:60] + "..." if len(rp.paper.title) > 60 else rp.paper.title,
                ", ".join(a.name for a in rp.paper.authors[:2]),
                f"{rp.relevance_score:.2f}"
            )
        
        console.print(table)
        
    except Exception as e:
        console.print(f"[red]✗[/red] Error finding related papers: {e}")
        raise typer.Exit(1)


@app.command()
def plan(
    source: str = typer.Argument(..., help="arXiv URL/ID or paper ID"),
):
    """Create a reproduction plan for a paper"""
    c = get_copilot()
    
    try:
        paper = c.load_paper(source)
        plan = c.plan_reproduction(paper)
        
        console.print(Panel.fit(
            f"[bold blue]Reproduction Plan: {paper.title}[/bold blue]",
            border_style="blue"
        ))
        
        console.print(f"\n[bold]Overview:[/bold]\n{plan.overview}")
        
        console.print(f"\n[bold]Prerequisites:[/bold]")
        for prereq in plan.prerequisites:
            console.print(f"  • {prereq}")
        
        console.print(f"\n[bold]Steps ({len(plan.steps)} total):[/bold]")
        for step in plan.steps[:10]:  # Show first 10
            status = "👤" if step.requires_human_input else "🤖"
            console.print(f"  {status} {step.number}. {step.description}")
        if len(plan.steps) > 10:
            console.print(f"  ... and {len(plan.steps) - 10} more steps")
        
        console.print(f"\n[dim]Estimated time: {plan.estimated_total_time}[/dim]")
        console.print(f"[dim]Compute: {plan.compute_requirements}[/dim]")
        
    except Exception as e:
        console.print(f"[red]✗[/red] Error creating plan: {e}")
        raise typer.Exit(1)


@app.command()
def list_papers(
    query: Optional[str] = typer.Option(None, help="Filter by query"),
):
    """List papers in memory"""
    c = get_copilot()
    
    if query:
        papers = c.memory.search(query)
    else:
        papers = c.memory.list_papers()
    
    if not papers:
        console.print("[yellow]No papers in memory[/yellow]")
        return
    
    table = Table(title=f"Papers in Memory ({len(papers)} total)")
    table.add_column("ID", style="dim")
    table.add_column("Title", style="cyan")
    table.add_column("Source", style="green")
    table.add_column("Date", style="yellow")
    
    for paper in papers:
        table.add_row(
            paper.id[:30] + "..." if len(paper.id) > 30 else paper.id,
            paper.title[:50] + "..." if len(paper.title) > 50 else paper.title,
            paper.source.value,
            str(paper.publication_date.date()) if paper.publication_date else "N/A"
        )
    
    console.print(table)


@app.command()
def chat(
    message: str = typer.Argument(..., help="Your question"),
    paper_id: Optional[str] = typer.Option(None, help="Paper ID for context"),
):
    """Chat about a paper or research topics"""
    c = get_copilot()
    
    paper = None
    if paper_id:
        paper = c.memory.get_paper(paper_id)
    
    try:
        response = c.chat(message, paper)
        console.print(f"[bold blue]Assistant:[/bold blue] {response}")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)


@app.command()
def export(
    paper_id: str = typer.Argument(..., help="Paper ID"),
    format: str = typer.Option("markdown", help="Export format (markdown, json)"),
    output: Optional[str] = typer.Option(None, help="Output file path"),
):
    """Export analysis to file"""
    c = get_copilot()
    
    analysis = c.memory.get_analysis(paper_id)
    if not analysis:
        console.print(f"[red]✗[/red] No analysis found for paper: {paper_id}")
        raise typer.Exit(1)
    
    try:
        content = c.export_analysis(analysis, format)
        
        if output:
            Path(output).write_text(content)
            console.print(f"[green]✓[/green] Exported to: {output}")
        else:
            console.print(content)
    except Exception as e:
        console.print(f"[red]✗[/red] Error exporting: {e}")
        raise typer.Exit(1)


@app.command()
def config(
    show: bool = typer.Option(True, help="Show current configuration"),
    init: bool = typer.Option(False, help="Create default config file"),
):
    """Manage configuration"""
    from .core.config import Config
    
    if init:
        config_path = Path("config.yaml")
        if config_path.exists():
            typer.confirm("Config file already exists. Overwrite?", abort=True)
        
        config = Config()
        config.save(str(config_path))
        console.print(f"[green]✓[/green] Created config file: {config_path.absolute()}")
        return
    
    if show:
        config_path = Path("config.yaml")
        if config_path.exists():
            config = Config.load(str(config_path))
        else:
            config = Config()
        
        console.print(Panel.fit(
            "[bold]Current Configuration[/bold]\n\n"
            f"LLM Provider: {config.llm.provider}\n"
            f"Model: {config.llm.model}\n"
            f"Local Model: {config.llm.local_model}\n"
            f"Temperature: {config.llm.temperature}\n"
            f"Max Tokens: {config.llm.max_tokens}\n\n"
            f"Enabled Tools:\n"
            f"  • arXiv: {'✓' if config.tools.arxiv else '✗'}\n"
            f"  • GitHub: {'✓' if config.tools.github else '✗'}\n"
            f"  • Papers With Code: {'✓' if config.tools.paperswithcode else '✗'}\n",
            border_style="blue"
        ))


@app.callback()
def main(
    version: bool = typer.Option(False, "--version", help="Show version"),
):
    """OpenResearch Copilot - Human-in-the-loop research assistant for CV/CG/World Models"""
    if version:
        console.print("OpenResearch Copilot v0.1.0")
        raise typer.Exit()


def main_entry():
    """Entry point for the CLI"""
    app()


if __name__ == "__main__":
    main_entry()
