"""Reproduction helper agent"""

from typing import List, Dict, Optional, Any
from ..core.models import Paper, AnalysisResult, ReproductionPlan, ReproductionStep
from .base import BaseAgent


class ReproductionHelperAgent(BaseAgent):
    """Agent that helps with paper reproduction"""
    
    def __init__(self, config):
        super().__init__(config, "ReproductionHelper")
    
    async def run(self, **kwargs) -> ReproductionPlan:
        """Run the reproduction helper agent (async interface)"""
        return self.create_plan(**kwargs)
    
    def create_plan(self, paper: Paper, analysis: AnalysisResult) -> ReproductionPlan:
        """
        Create a detailed reproduction plan.
        
        Args:
            paper: Paper to reproduce
            analysis: Analysis of the paper
            
        Returns:
            Detailed reproduction plan
        """
        self.log(f"Creating reproduction plan for: {paper.title}")
        
        # Generate overview
        overview = self._generate_overview(paper, analysis)
        
        # Generate prerequisites
        prerequisites = self._generate_prerequisites(paper, analysis)
        
        # Generate environment setup steps
        env_steps = self._generate_env_steps(paper)
        
        # Generate data preparation steps
        data_steps = self._generate_data_steps(analysis)
        
        # Generate training steps
        training_steps = self._generate_training_steps(analysis)
        
        # Generate evaluation steps
        eval_steps = self._generate_eval_steps(analysis)
        
        # Flatten all steps
        all_steps = []
        step_number = 1
        
        for step in env_steps + data_steps + training_steps + eval_steps:
            step.number = step_number
            all_steps.append(step)
            step_number += 1
        
        return ReproductionPlan(
            paper=paper,
            overview=overview,
            prerequisites=prerequisites,
            environment_setup=env_steps,
            data_preparation=data_steps,
            training_steps=training_steps,
            evaluation_steps=eval_steps,
            expected_results=self._generate_expected_results(analysis),
            known_issues=self._generate_known_issues(paper, analysis),
            estimated_total_time=self._estimate_total_time(env_steps, data_steps, training_steps, eval_steps),
            compute_requirements=self._estimate_compute_requirements(analysis),
            steps=all_steps,
        )
    
    def _generate_overview(self, paper: Paper, analysis: AnalysisResult) -> str:
        """Generate plan overview"""
        return f"""This plan helps reproduce the paper "{paper.title}".

Key Contributions:
{chr(10).join(f"- {c}" for c in analysis.key_contributions[:3]) if analysis.key_contributions else "- See paper for details"}

Code Availability: {"Yes - " + paper.code_url if paper.code_url else "Not found"}

The reproduction will follow the methodology described in the paper and attempt to achieve similar results."""
    
    def _generate_prerequisites(self, paper: Paper, analysis: AnalysisResult) -> List[str]:
        """Generate prerequisites list"""
        prereqs = [
            "Python 3.9 or higher",
            "Git",
            "Basic understanding of deep learning frameworks (PyTorch/TensorFlow)",
        ]
        
        # Check if CUDA is likely needed
        experiments = analysis.experiments
        if experiments and experiments.compute_requirements:
            if "gpu" in experiments.compute_requirements.lower() or "cuda" in experiments.compute_requirements.lower():
                prereqs.append("NVIDIA GPU with CUDA support")
        
        if paper.code_url:
            prereqs.append(f"Access to code repository: {paper.code_url}")
        
        return prereqs
    
    def _generate_env_steps(self, paper: Paper) -> List[ReproductionStep]:
        """Generate environment setup steps"""
        steps = []
        
        if paper.code_url:
            steps.append(ReproductionStep(
                number=0,
                description="Clone the official code repository",
                command=f"git clone {paper.code_url}",
                expected_output="Repository cloned to local directory",
                estimated_time="1-2 minutes",
                validation_check="Directory exists and contains code files",
                requires_human_input=False,
            ))
        
        steps.append(ReproductionStep(
            number=0,
            description="Create a virtual environment",
            command="python -m venv venv && source venv/bin/activate",
            expected_output="Virtual environment activated",
            estimated_time="1 minute",
            validation_check="(venv) prefix in terminal",
            requires_human_input=False,
        ))
        
        steps.append(ReproductionStep(
            number=0,
            description="Install dependencies",
            command="pip install -r requirements.txt # or pip install -e .",
            expected_output="All dependencies installed",
            estimated_time="5-10 minutes",
            validation_check="pip list shows required packages",
            pitfalls=["CUDA version mismatch with PyTorch", "Missing system dependencies"],
            requires_human_input=True,
        ))
        
        return steps
    
    def _generate_data_steps(self, analysis: AnalysisResult) -> List[ReproductionStep]:
        """Generate data preparation steps"""
        steps = []
        experiments = analysis.experiments
        
        if experiments and experiments.datasets:
            for dataset in experiments.datasets:
                steps.append(ReproductionStep(
                    number=0,
                    description=f"Download dataset: {dataset}",
                    command=f"# Follow instructions for {dataset} download",
                    expected_output=f"Dataset {dataset} available locally",
                    estimated_time="30-120 minutes (depends on dataset size)",
                    validation_check=f"Dataset files present in data directory",
                    pitfalls=["Dataset requires registration/approval", "Large download size"],
                    requires_human_input=True,
                ))
        
        steps.append(ReproductionStep(
            number=0,
            description="Verify data format",
            command="# Run data loading test script if available",
            expected_output="Data loads without errors",
            estimated_time="5 minutes",
            validation_check="Data samples look correct",
            requires_human_input=False,
        ))
        
        return steps
    
    def _generate_training_steps(self, analysis: AnalysisResult) -> List[ReproductionStep]:
        """Generate training steps"""
        steps = []
        
        steps.append(ReproductionStep(
            number=0,
            description="Review hyperparameters",
            command="# Check paper section and config files for hyperparameters",
            expected_output="Documented hyperparameters",
            estimated_time="10-15 minutes",
            validation_check="All key hyperparameters identified",
            requires_human_input=True,
        ))
        
        steps.append(ReproductionStep(
            number=0,
            description="Run initial test (single batch/epoch)",
            command="python train.py --epochs 1 --batch_size 2 # or equivalent",
            expected_output="Training runs without errors for one iteration",
            estimated_time="5-10 minutes",
            validation_check="Loss is computed and backprop works",
            pitfalls=["Out of memory errors", "Data loading issues"],
            requires_human_input=False,
        ))
        
        steps.append(ReproductionStep(
            number=0,
            description="Run full training",
            command="python train.py # with full hyperparameters",
            expected_output="Training completes, model checkpoints saved",
            estimated_time="Varies (hours to days)",
            validation_check="Training loss decreases, metrics improve",
            pitfalls=["Training instability", "NaN losses", "Resource exhaustion"],
            requires_human_input=False,
        ))
        
        return steps
    
    def _generate_eval_steps(self, analysis: AnalysisResult) -> List[ReproductionStep]:
        """Generate evaluation steps"""
        steps = []
        experiments = analysis.experiments
        
        steps.append(ReproductionStep(
            number=0,
            description="Run evaluation script",
            command="python eval.py # or equivalent",
            expected_output="Evaluation metrics computed",
            estimated_time="10-30 minutes",
            validation_check="Metrics are computed without errors",
            requires_human_input=False,
        ))
        
        if experiments and experiments.metrics:
            steps.append(ReproductionStep(
                number=0,
                description="Compare with paper results",
                command="# Create comparison table",
                expected_output="Comparison table showing paper vs reproduction",
                estimated_time="15 minutes",
                validation_check="Results are within reasonable range of paper",
                pitfalls=["Different evaluation protocol", "Missing implementation details"],
                requires_human_input=True,
            ))
        
        return steps
    
    def _generate_expected_results(self, analysis: AnalysisResult) -> Dict[str, Any]:
        """Generate expected results description"""
        experiments = analysis.experiments
        
        results = {
            "description": "Results should match or closely approximate those reported in the paper.",
        }
        
        if experiments and experiments.metrics:
            results["metrics"] = experiments.metrics
        if experiments and experiments.key_results:
            results["key_results"] = experiments.key_results
        
        return results
    
    def _generate_known_issues(self, paper: Paper, analysis: AnalysisResult) -> List[str]:
        """Generate list of known issues"""
        issues = [
            "Random seed differences may cause slight variation in results",
            "Hardware differences (GPU model, CUDA version) may affect numerical precision",
        ]
        
        methodology = analysis.methodology
        if methodology and methodology.limitations:
            issues.extend(methodology.limitations)
        
        if not paper.code_url:
            issues.append("No official code available - reproduction relies on paper description only")
        
        return issues
    
    def _estimate_total_time(self, *step_lists: List[ReproductionStep]) -> str:
        """Estimate total reproduction time"""
        # This is a rough estimate
        return "4-72 hours (highly dependent on dataset size, model complexity, and hardware)"
    
    def _estimate_compute_requirements(self, analysis: AnalysisResult) -> str:
        """Estimate compute requirements"""
        experiments = analysis.experiments
        
        if experiments and experiments.compute_requirements:
            return experiments.compute_requirements
        
        return "GPU recommended (check paper for specific requirements)"
    
    def troubleshoot(self, error_message: str, context: Dict[str, Any]) -> List[str]:
        """Provide troubleshooting suggestions for common issues"""
        suggestions = []
        
        error_lower = error_message.lower()
        
        if "cuda" in error_lower or "gpu" in error_lower:
            suggestions.extend([
                "Verify CUDA installation: nvidia-smi",
                "Check PyTorch CUDA version matches system CUDA: python -c 'import torch; print(torch.version.cuda)'",
                "Try running on CPU to isolate the issue",
            ])
        
        if "memory" in error_lower or "oom" in error_lower:
            suggestions.extend([
                "Reduce batch size",
                "Use gradient accumulation",
                "Enable mixed precision training (fp16/bf16)",
                "Check for memory leaks in data loading",
            ])
        
        if "import" in error_lower or "module" in error_lower:
            suggestions.extend([
                "Verify all dependencies are installed: pip list",
                "Check Python path includes the project directory",
                "Ensure you're in the correct virtual environment",
            ])
        
        if not suggestions:
            suggestions.append("Search for the error message in the repository's issues")
            suggestions.append("Check if there's a troubleshooting section in the README")
        
        return suggestions
