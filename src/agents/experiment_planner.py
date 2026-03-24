"""Experiment planning agent"""

from typing import List, Dict, Optional, Any
from ..core.models import Paper, AnalysisResult
from .base import BaseAgent


class ExperimentPlannerAgent(BaseAgent):
    """Agent for planning experiments based on paper analysis"""
    
    def __init__(self, config):
        super().__init__(config, "ExperimentPlanner")
    
    async def run(self, **kwargs) -> Dict:
        """Run the experiment planner agent (async interface)"""
        return self.create_experiment_plan(**kwargs)
    
    def create_experiment_plan(
        self,
        paper: Paper,
        analysis: AnalysisResult,
        available_resources: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create an experiment plan based on the paper.
        
        Args:
            paper: The paper to reproduce
            analysis: Analysis result from PaperReaderAgent
            available_resources: Available compute resources (GPUs, etc.)
            
        Returns:
            Experiment plan with steps and resource estimates
        """
        self.log(f"Creating experiment plan for: {paper.title}")
        
        available_resources = available_resources or {}
        
        # Analyze what experiments need to be run
        experiments = analysis.experiments
        
        plan = {
            "paper_id": paper.id,
            "title": f"Reproduction: {paper.title}",
            "phases": [],
            "estimated_time": "Unknown",
            "resource_requirements": {},
            "prerequisites": [],
        }
        
        # Phase 1: Environment setup
        phase1 = {
            "name": "Environment Setup",
            "steps": self._generate_setup_steps(paper, analysis),
            "estimated_time": "30-60 minutes",
        }
        plan["phases"].append(phase1)
        
        # Phase 2: Data preparation
        phase2 = {
            "name": "Data Preparation",
            "steps": self._generate_data_steps(experiments),
            "estimated_time": "1-4 hours",
        }
        plan["phases"].append(phase2)
        
        # Phase 3: Training
        phase3 = {
            "name": "Training",
            "steps": self._generate_training_steps(analysis),
            "estimated_time": self._estimate_training_time(analysis),
        }
        plan["phases"].append(phase3)
        
        # Phase 4: Evaluation
        phase4 = {
            "name": "Evaluation",
            "steps": self._generate_evaluation_steps(experiments),
            "estimated_time": "30 minutes - 2 hours",
        }
        plan["phases"].append(phase4)
        
        return plan
    
    def _generate_setup_steps(self, paper: Paper, analysis: AnalysisResult) -> List[Dict]:
        """Generate environment setup steps"""
        steps = []
        
        # Check dependencies
        if paper.code_url:
            steps.append({
                "description": "Clone the official repository",
                "command": f"git clone {paper.code_url}",
                "validation": "Repository cloned successfully",
            })
            steps.append({
                "description": "Install dependencies from requirements.txt or setup.py",
                "command": "pip install -r requirements.txt",
                "validation": "Dependencies installed without errors",
            })
        
        # Check CUDA requirements
        steps.append({
            "description": "Verify CUDA availability (if needed)",
            "command": "nvidia-smi && python -c 'import torch; print(torch.cuda.is_available())'",
            "validation": "CUDA is available",
        })
        
        return steps
    
    def _generate_data_steps(self, experiments: Any) -> List[Dict]:
        """Generate data preparation steps"""
        steps = []
        
        if experiments and experiments.datasets:
            for dataset in experiments.datasets:
                steps.append({
                    "description": f"Download and prepare dataset: {dataset}",
                    "command": f"# Follow dataset instructions for {dataset}",
                    "validation": f"Dataset {dataset} is accessible",
                })
        else:
            steps.append({
                "description": "Download datasets mentioned in the paper",
                "command": "# Check paper for dataset download instructions",
                "validation": "Datasets downloaded",
            })
        
        steps.append({
            "description": "Preprocess data (if required)",
            "command": "# Run data preprocessing scripts",
            "validation": "Data is in the expected format",
        })
        
        return steps
    
    def _generate_training_steps(self, analysis: AnalysisResult) -> List[Dict]:
        """Generate training steps"""
        steps = []
        
        methodology = analysis.methodology
        if methodology:
            steps.append({
                "description": "Review model architecture and hyperparameters",
                "command": "# Check config files and paper for hyperparameters",
                "validation": "Hyperparameters documented",
            })
        
        steps.extend([
            {
                "description": "Run training script",
                "command": "python train.py # or equivalent",
                "validation": "Training completes without errors",
            },
            {
                "description": "Monitor training progress",
                "command": "# Check loss curves, validation metrics",
                "validation": "Metrics look reasonable",
            },
        ])
        
        return steps
    
    def _generate_evaluation_steps(self, experiments: Any) -> List[Dict]:
        """Generate evaluation steps"""
        steps = []
        
        if experiments and experiments.metrics:
            for metric in experiments.metrics:
                steps.append({
                    "description": f"Compute {metric}",
                    "command": f"# Run evaluation for {metric}",
                    "validation": f"{metric} computed successfully",
                })
        
        steps.append({
            "description": "Compare results with paper",
            "command": "# Create comparison table",
            "validation": "Results are within reasonable range of paper",
        })
        
        return steps
    
    def _estimate_training_time(self, analysis: AnalysisResult) -> str:
        """Estimate training time based on paper analysis"""
        # Look for clues in the paper
        experiments = analysis.experiments
        if experiments and experiments.compute_requirements:
            return experiments.compute_requirements
        
        # Default estimate
        return "4-48 hours (depends on hardware and dataset size)"
    
    def suggest_ablation_studies(self, analysis: AnalysisResult) -> List[Dict]:
        """Suggest ablation studies to understand the method better"""
        suggestions = []
        
        methodology = analysis.methodology
        if methodology and methodology.key_components:
            for component in methodology.key_components:
                suggestions.append({
                    "name": f"Ablation: Remove {component}",
                    "description": f"Train without {component} to measure its contribution",
                    "expected_insight": f"Understand importance of {component}",
                })
        
        return suggestions
    
    def estimate_resources(
        self,
        analysis: AnalysisResult,
        hardware_config: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Estimate compute resources needed"""
        return {
            "gpu_memory": "Unknown (check paper for model size)",
            "training_time": self._estimate_training_time(analysis),
            "storage": "Unknown (depends on dataset size)",
            "recommendations": [
                "Check paper for hardware specifications",
                "Start with smaller datasets for initial testing",
                "Use mixed precision training to reduce memory usage",
            ],
        }
