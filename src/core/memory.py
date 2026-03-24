"""Memory management for conversations and paper history"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .models import Paper, AnalysisResult, ReproductionPlan, WorkflowStep


class MemoryManager:
    """Manages persistent storage of papers, analyses, and conversations"""
    
    def __init__(self, storage_dir: str = "./.orc_memory"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        self.papers: Dict[str, Paper] = {}
        self.analyses: Dict[str, AnalysisResult] = {}
        self.plans: Dict[str, ReproductionPlan] = {}
        self.conversations: List[Dict[str, Any]] = []
        
        self._load()
    
    def _load(self) -> None:
        """Load persisted data"""
        papers_file = self.storage_dir / "papers.json"
        if papers_file.exists():
            with open(papers_file) as f:
                data = json.load(f)
                for k, v in data.items():
                    self.papers[k] = Paper.model_validate(v)
    
    def _save(self) -> None:
        """Persist data to disk"""
        papers_file = self.storage_dir / "papers.json"
        with open(papers_file, "w") as f:
            json.dump(
                {k: v.model_dump() for k, v in self.papers.items()},
                f,
                indent=2,
                default=str
            )
    
    def store_paper(self, paper: Paper) -> None:
        """Store a paper"""
        self.papers[paper.id] = paper
        self._save()
    
    def get_paper(self, paper_id: str) -> Optional[Paper]:
        """Retrieve a paper by ID"""
        return self.papers.get(paper_id)
    
    def list_papers(self) -> List[Paper]:
        """List all stored papers"""
        return list(self.papers.values())
    
    def store_analysis(self, analysis: AnalysisResult) -> None:
        """Store an analysis result"""
        self.analyses[analysis.paper.id] = analysis
        # TODO: Persist to disk
    
    def get_analysis(self, paper_id: str) -> Optional[AnalysisResult]:
        """Retrieve analysis for a paper"""
        return self.analyses.get(paper_id)
    
    def store_reproduction_plan(self, plan: ReproductionPlan) -> None:
        """Store a reproduction plan"""
        self.plans[plan.paper.id] = plan
        # TODO: Persist to disk
    
    def get_reproduction_plan(self, paper_id: str) -> Optional[ReproductionPlan]:
        """Retrieve reproduction plan for a paper"""
        return self.plans.get(paper_id)
    
    def log_conversation(self, role: str, content: str, metadata: Optional[Dict] = None) -> None:
        """Log a conversation turn"""
        self.conversations.append({
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "content": content,
            "metadata": metadata or {}
        })
        # TODO: Persist
    
    def search(self, query: str) -> List[Paper]:
        """Search stored papers"""
        # Simple keyword search
        results = []
        query_lower = query.lower()
        for paper in self.papers.values():
            if (query_lower in paper.title.lower() or 
                query_lower in paper.abstract.lower()):
                results.append(paper)
        return results
