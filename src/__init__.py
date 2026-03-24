"""
OpenResearch Copilot - Human-in-the-loop research assistant for CV/CG/World Models
"""

from .core.copilot import OpenResearchCopilot
from .core.models import Paper, AnalysisResult, ReproductionPlan

__version__ = "0.1.0"
__all__ = ["OpenResearchCopilot", "Paper", "AnalysisResult", "ReproductionPlan"]
