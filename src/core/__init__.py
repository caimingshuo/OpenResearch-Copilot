"""Core modules for OpenResearch Copilot"""

from .copilot import OpenResearchCopilot
from .models import Paper, AnalysisResult, ReproductionPlan, WorkflowStep

__all__ = [
    "OpenResearchCopilot",
    "Paper", 
    "AnalysisResult",
    "ReproductionPlan",
    "WorkflowStep",
]
