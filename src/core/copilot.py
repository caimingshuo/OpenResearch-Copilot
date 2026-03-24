"""
OpenResearch Copilot - Main Interface

Human-in-the-loop research assistant for Computer Vision, Graphics, and World Models
"""

import os
from pathlib import Path
from typing import List, Optional, Dict, Any, Callable
from datetime import datetime
import asyncio

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .models import (
    Paper, AnalysisResult, ReproductionPlan, RelatedPaper, 
    ComparisonResult, DomainType, WorkflowStep
)
from .config import Config
from .memory import MemoryManager
from .workflow import WorkflowEngine
from ..agents.paper_reader import PaperReaderAgent
from ..agents.code_explorer import CodeExplorerAgent
from ..agents.experiment_planner import ExperimentPlannerAgent
from ..agents.reproduction_helper import ReproductionHelperAgent
from ..tools.arxiv import ArxivTool
from ..tools.github import GitHubTool
from ..tools.paperswithcode import PapersWithCodeTool


console = Console()


class OpenResearchCopilot:
    """
    Main interface for OpenResearch Copilot.
    
    Provides human-in-the-loop assistance for understanding and reproducing
    research papers in Computer Vision, Graphics, and World Models.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the copilot.
        
        Args:
            config_path: Path to configuration file (default: config.yaml in cwd)
        """
        self.config = Config.load(config_path or "config.yaml")
        self.memory = MemoryManager()
        self.workflow = WorkflowEngine()
        
        # Initialize agents
        self.paper_reader = PaperReaderAgent(self.config)
        self.code_explorer = CodeExplorerAgent(self.config)
        self.experiment_planner = ExperimentPlannerAgent(self.config)
        self.reproduction_helper = ReproductionHelperAgent(self.config)
        
        # Initialize tools
        self.tools = {
            "arxiv": ArxivTool(),
            "github": GitHubTool(),
            "paperswithcode": PapersWithCodeTool(),
        }
        
        # User interaction callback
        self._input_callback: Optional[Callable[[str], str]] = None
        
        console.print(Panel.fit(
            "[bold blue]🚀 OpenResearch Copilot initialized[/bold blue]\n"
            "[dim]Human-in-the-loop research assistant for CV/CG/World Models[/dim]",
            border_style="blue"
        ))
    
    def set_input_callback(self, callback: Callable[[str], str]) -> None:
        """Set custom input callback for human interaction."""
        self._input_callback = callback
    
    def _ask_human(self, prompt: str) -> str:
        """Ask for human input."""
        if self._input_callback:
            return self._input_callback(prompt)
        return console.input(f"[yellow]{prompt}[/yellow] ")
    
    def load_paper(self, source: str) -> Paper:
        """
        Load a paper from various sources.
        
        Args:
            source: arXiv URL/ID, PDF path, or DOI
            
        Returns:
            Paper object
        """
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Loading paper...", total=None)
            
            # Detect source type
            if "arxiv.org" in source or source.lower().startswith("arxiv:"):
                paper = self.tools["arxiv"].fetch_paper(source)
            elif source.endswith(".pdf"):
                paper = self._load_pdf(source)
            else:
                raise ValueError(f"Unsupported source: {source}")
            
            # Try to find associated code
            paper = self._enrich_with_code(paper)
            
            # Store in memory
            self.memory.store_paper(paper)
            
            progress.update(task, completed=True)
        
        console.print(f"[green]✓[/green] Loaded: [bold]{paper.title}[/bold]")
        console.print(f"   Authors: {', '.join(a.name for a in paper.authors[:3])}{'...' if len(paper.authors) > 3 else ''}")
        
        return paper
    
    def _load_pdf(self, path: str) -> Paper:
        """Load paper from PDF file."""
        # TODO: Implement PDF parsing
        raise NotImplementedError("PDF loading not yet implemented")
    
    def _enrich_with_code(self, paper: Paper) -> Paper:
        """Try to find associated code repository."""
        # Try PapersWithCode
        code_info = self.tools["paperswithcode"].find_implementation(paper.title)
        if code_info:
            paper.code_url = code_info.get("url")
            paper.metadata["code_stars"] = code_info.get("stars")
            paper.metadata["code_framework"] = code_info.get("framework")
        
        # Also try arXiv page for links
        if not paper.code_url and paper.source.value == "arxiv":
            github_url = self.tools["arxiv"].extract_github_link(paper.url)
            if github_url:
                paper.code_url = github_url
        
        return paper
    
    def analyze(
        self,
        paper: Paper,
        focus: Optional[List[str]] = None,
        interactive: bool = True,
        domain_hint: Optional[DomainType] = None
    ) -> AnalysisResult:
        """
        Analyze a paper with human-in-the-loop interaction.
        
        Args:
            paper: Paper to analyze
            focus: Specific aspects to focus on (methodology, experiments, etc.)
            interactive: Whether to ask for human input at key steps
            domain_hint: Hint about the domain if known
            
        Returns:
            Complete analysis result
        """
        focus = focus or ["methodology", "experiments"]
        
        console.print(f"\n[bold]📄 Analyzing Paper[/bold]: {paper.title}")
        console.print("=" * 60)
        
        # Step 1: Detect domain
        if not domain_hint:
            domain_hint = self._detect_domain(paper)
        console.print(f"[dim]Detected domain: {domain_hint.value}[/dim]")
        
        # Step 2: Read and understand the paper
        console.print("\n[blue]Step 1: Reading paper...[/blue]")
        with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
            progress.add_task("Extracting key information...", total=None)
            sections = self.paper_reader.read_paper(paper)
        
        if interactive:
            response = self._ask_human("Does the extracted information look correct? [y/n/correct]: ")
            if response.lower() == "n":
                corrections = self._ask_human("What should be corrected? ")
                # TODO: Apply corrections
        
        # Step 3: Analyze methodology
        if "methodology" in focus:
            console.print("\n[blue]Step 2: Analyzing methodology...[/blue]")
            methodology = self.paper_reader.analyze_methodology(paper, sections)
            
            if interactive:
                console.print(f"\n[dim]Key approach: {methodology.approach[:200]}...[/dim]")
                response = self._ask_human("Want me to explain any component in detail? [component name/n]: ")
                if response.lower() not in ["n", "no", ""]:
                    detail = self.paper_reader.explain_component(paper, response)
                    console.print(Panel(detail, title=f"Component: {response}"))
        
        # Step 4: Analyze experiments
        if "experiments" in focus:
            console.print("\n[blue]Step 3: Analyzing experiments...[/blue]")
            experiments = self.paper_reader.analyze_experiments(paper, sections)
        
        # Step 5: Code exploration (if available)
        if paper.code_url and "code" in focus:
            console.print(f"\n[blue]Step 4: Exploring code at {paper.code_url}...[/blue]")
            code_analysis = self.code_explorer.analyze_repository(paper.code_url)
            paper.metadata["code_analysis"] = code_analysis
        
        # Compile final result
        analysis = AnalysisResult(
            paper=paper,
            domain=domain_hint,
            summary=self._generate_summary(sections),
            key_contributions=self._extract_contributions(sections),
            methodology=methodology if "methodology" in focus else None,
            experiments=experiments if "experiments" in focus else None,
            sections=sections,
            related_work_suggestions=[],
            reproduction_notes=self._generate_reproduction_notes(paper, sections),
            critical_analysis=self._generate_critical_analysis(sections),
            questions_for_authors=self._generate_questions(sections),
        )
        
        # Store analysis
        self.memory.store_analysis(analysis)
        
        console.print("\n[green]✓ Analysis complete![/green]")
        return analysis
    
    def _detect_domain(self, paper: Paper) -> DomainType:
        """Detect the research domain from paper content."""
        # Simple keyword-based detection
        text = (paper.title + " " + paper.abstract).lower()
        
        cv_keywords = ["vision", "image", "detection", "segmentation", "classification", 
                      "cnn", "transformer", "diffusion", "gan", "neural rendering"]
        cg_keywords = ["graphics", "rendering", "geometry", "mesh", "gaussian splatting",
                      "nerf", "3d", "animation", "simulation"]
        wm_keywords = ["world model", "model-based", "rl", "reinforcement", "environment",
                      "prediction", "control", "planning", "dreamer", "muzero"]
        
        cv_score = sum(1 for k in cv_keywords if k in text)
        cg_score = sum(1 for k in cg_keywords if k in text)
        wm_score = sum(1 for k in wm_keywords if k in text)
        
        if cg_score >= cv_score and cg_score >= wm_score:
            return DomainType.CG
        elif wm_score >= cv_score:
            return DomainType.WORLD_MODELS
        return DomainType.CV
    
    def _generate_summary(self, sections: List[Any]) -> str:
        """Generate overall paper summary."""
        # TODO: Implement proper summarization
        return "Summary generation not yet implemented"
    
    def _extract_contributions(self, sections: List[Any]) -> List[str]:
        """Extract key contributions."""
        # TODO: Implement
        return []
    
    def _generate_reproduction_notes(self, paper: Paper, sections: List[Any]) -> str:
        """Generate notes for reproduction."""
        return f"Code available at: {paper.code_url or 'Not found'}"
    
    def _generate_critical_analysis(self, sections: List[Any]) -> str:
        """Generate critical analysis."""
        # TODO: Implement
        return "Critical analysis not yet implemented"
    
    def _generate_questions(self, sections: List[Any]) -> List[str]:
        """Generate questions for authors."""
        # TODO: Implement
        return []
    
    def find_related(
        self,
        paper: Paper,
        sources: Optional[List[str]] = None,
        max_results: int = 20
    ) -> List[RelatedPaper]:
        """
        Find related papers.
        
        Args:
            paper: Reference paper
            sources: Sources to search (arxiv, paperswithcode, etc.)
            max_results: Maximum number of results
            
        Returns:
            List of related papers with relevance scores
        """
        sources = sources or ["arxiv", "paperswithcode"]
        related = []
        
        console.print(f"\n[bold]🔍 Finding related papers for:[/bold] {paper.title}")
        
        if "arxiv" in sources:
            arxiv_papers = self.tools["arxiv"].search_similar(paper, limit=max_results//2)
            for p in arxiv_papers:
                related.append(RelatedPaper(
                    paper=p,
                    relevance_score=0.8,  # TODO: Calculate properly
                    relationship="similar_topic",
                    key_differences=[]
                ))
        
        console.print(f"[green]✓[/green] Found {len(related)} related papers")
        return related[:max_results]
    
    def compare(self, paper1: Paper, papers: List[Paper]) -> ComparisonResult:
        """
        Compare papers.
        
        Args:
            paper1: Primary paper
            papers: Papers to compare against
            
        Returns:
            Comparison result
        """
        console.print(f"\n[bold]📊 Comparing {len(papers) + 1} papers[/bold]")
        
        # TODO: Implement detailed comparison
        return ComparisonResult(
            papers=[paper1] + papers,
            comparison_table={},
            key_differences=[],
            common_approaches=[],
            trade_offs=[]
        )
    
    def plan_reproduction(self, paper: Paper) -> ReproductionPlan:
        """
        Create a step-by-step reproduction plan.
        
        Args:
            paper: Paper to reproduce
            
        Returns:
            Detailed reproduction plan
        """
        console.print(f"\n[bold]🛠️ Planning reproduction for:[/bold] {paper.title}")
        
        # Check if we have analysis
        analysis = self.memory.get_analysis(paper.id)
        if not analysis:
            console.print("[yellow]⚠ No analysis found. Running analysis first...[/yellow]")
            analysis = self.analyze(paper, focus=["methodology", "experiments"])
        
        # Generate plan
        plan = self.reproduction_helper.create_plan(paper, analysis)
        
        # Store in memory
        self.memory.store_reproduction_plan(plan)
        
        console.print(f"[green]✓[/green] Reproduction plan created ({len(plan.steps)} steps)")
        console.print(f"   Estimated time: {plan.estimated_total_time}")
        console.print(f"   Compute: {plan.compute_requirements}")
        
        return plan
    
    def execute_reproduction_step(
        self,
        plan: ReproductionPlan,
        step_number: int,
        dry_run: bool = True
    ) -> bool:
        """
        Execute a single reproduction step.
        
        Args:
            plan: Reproduction plan
            step_number: Step to execute
            dry_run: If True, only show what would be done
            
        Returns:
            True if successful
        """
        if step_number < 1 or step_number > len(plan.steps):
            raise ValueError(f"Invalid step number: {step_number}")
        
        step = plan.steps[step_number - 1]
        
        console.print(f"\n[bold]Step {step.number}:[/bold] {step.description}")
        console.print(f"[dim]Expected output:[/dim] {step.expected_output or 'N/A'}")
        
        if step.pitfalls:
            console.print(f"[yellow]⚠ Common pitfalls:[/yellow]")
            for pitfall in step.pitfalls:
                console.print(f"  • {pitfall}")
        
        if dry_run:
            console.print(f"[dim](Dry run - not executing)[/dim]")
            return True
        
        if step.requires_human_input:
            response = self._ask_human("Execute this step? [y/n/skip/modify]: ")
            if response.lower() in ["skip", "s"]:
                return True
            if response.lower() in ["n", "no"]:
                return False
        
        # TODO: Execute command
        console.print("[green]✓[/green] Step executed")
        return True
    
    def chat(self, query: str, paper: Optional[Paper] = None) -> str:
        """
        Chat about a paper or general research topics.
        
        Args:
            query: User question
            paper: Optional paper context
            
        Returns:
            Response
        """
        if paper:
            context = f"Paper: {paper.title}\nAbstract: {paper.abstract[:500]}..."
            # TODO: Implement RAG over paper content
            return f"Based on the paper... [TODO: Implement chat]"
        
        return "[TODO: Implement general chat]"
    
    def export_analysis(self, analysis: AnalysisResult, format: str = "markdown") -> str:
        """
        Export analysis in various formats.
        
        Args:
            analysis: Analysis to export
            format: Output format (markdown, json, html)
            
        Returns:
            Formatted string
        """
        if format == "markdown":
            return self._export_markdown(analysis)
        elif format == "json":
            return analysis.model_dump_json(indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _export_markdown(self, analysis: AnalysisResult) -> str:
        """Export as Markdown."""
        lines = [
            f"# Analysis: {analysis.paper.title}",
            "",
            f"**Authors:** {', '.join(a.name for a in analysis.paper.authors)}",
            f"**Venue:** {analysis.paper.venue or 'Preprint'}",
            f"**Date:** {analysis.paper.publication_date or 'Unknown'}",
            "",
            "## Summary",
            analysis.summary,
            "",
            "## Key Contributions",
        ]
        for contrib in analysis.key_contributions:
            lines.append(f"- {contrib}")
        
        lines.extend([
            "",
            "## Reproduction Notes",
            analysis.reproduction_notes,
        ])
        
        return "\n".join(lines)
