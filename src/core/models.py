"""Data models for OpenResearch Copilot"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Literal
from enum import Enum
from pydantic import BaseModel, Field


class DomainType(str, Enum):
    """Supported research domains"""
    CV = "computer_vision"
    CG = "computer_graphics"
    WORLD_MODELS = "world_models"


class PaperSource(str, Enum):
    """Paper source types"""
    ARXIV = "arxiv"
    OPENREVIEW = "openreview"
    PDF = "pdf"
    URL = "url"


class Author(BaseModel):
    """Paper author"""
    name: str
    affiliation: Optional[str] = None
    email: Optional[str] = None


class Paper(BaseModel):
    """Research paper representation"""
    id: str = Field(..., description="Unique identifier")
    title: str
    authors: List[Author]
    abstract: str
    url: str
    source: PaperSource
    pdf_url: Optional[str] = None
    code_url: Optional[str] = None
    publication_date: Optional[datetime] = None
    venue: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)
    domain: Optional[DomainType] = None
    raw_text: Optional[str] = None  # Full paper text if available
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def __str__(self) -> str:
        return f"{self.title} ({self.venue or 'Preprint'})"


class SectionAnalysis(BaseModel):
    """Analysis of a paper section"""
    title: str
    summary: str
    key_points: List[str]
    technical_details: Optional[str] = None
    questions: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1, default=0.8)


class MethodologyAnalysis(BaseModel):
    """Analysis of paper methodology"""
    approach: str
    architecture: Optional[str] = None
    key_components: List[str]
    innovations: List[str]
    limitations: List[str]
    assumptions: List[str]


class ExperimentAnalysis(BaseModel):
    """Analysis of experiments"""
    datasets: List[str]
    metrics: List[str]
    baselines: List[str]
    key_results: List[str]
    compute_requirements: Optional[str] = None
    reproducibility_score: float = Field(ge=0, le=1)


class AnalysisResult(BaseModel):
    """Complete paper analysis result"""
    paper: Paper
    domain: DomainType
    summary: str
    key_contributions: List[str]
    methodology: MethodologyAnalysis
    experiments: ExperimentAnalysis
    sections: List[SectionAnalysis]
    related_work_suggestions: List[str]
    reproduction_notes: str
    critical_analysis: str
    questions_for_authors: List[str]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)


class ReproductionStep(BaseModel):
    """Single reproduction step"""
    number: int
    description: str
    command: Optional[str] = None
    expected_output: Optional[str] = None
    estimated_time: Optional[str] = None
    dependencies: List[str] = Field(default_factory=list)
    pitfalls: List[str] = Field(default_factory=list)
    validation_check: Optional[str] = None
    requires_human_input: bool = False


class ReproductionPlan(BaseModel):
    """Plan for reproducing paper results"""
    paper: Paper
    overview: str
    prerequisites: List[str]
    environment_setup: List[ReproductionStep]
    data_preparation: List[ReproductionStep]
    training_steps: List[ReproductionStep]
    evaluation_steps: List[ReproductionStep]
    expected_results: Dict[str, Any]
    known_issues: List[str]
    estimated_total_time: str
    compute_requirements: str
    steps: List[ReproductionStep] = Field(default_factory=list)  # Flattened list


class WorkflowStep(BaseModel):
    """Human-in-the-loop workflow step"""
    id: str
    name: str
    description: str
    status: Literal["pending", "in_progress", "awaiting_input", "completed", "skipped", "failed"]
    agent_name: str
    input_data: Dict[str, Any] = Field(default_factory=dict)
    output_data: Dict[str, Any] = Field(default_factory=dict)
    human_input: Optional[str] = None
    reasoning: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class RelatedPaper(BaseModel):
    """Related paper suggestion"""
    paper: Paper
    relevance_score: float = Field(ge=0, le=1)
    relationship: str  # e.g., "extends", "contradicts", "similar_approach"
    key_differences: List[str]


class ComparisonResult(BaseModel):
    """Comparison between papers"""
    papers: List[Paper]
    comparison_table: Dict[str, List[str]]  # metric -> values
    key_differences: List[str]
    common_approaches: List[str]
    trade_offs: List[str]


class ToolResult(BaseModel):
    """Result from a tool execution"""
    tool_name: str
    success: bool
    data: Any
    error: Optional[str] = None
    execution_time: float
