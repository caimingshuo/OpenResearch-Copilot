"""Workflow engine for human-in-the-loop processes"""

from typing import List, Dict, Any, Optional, Callable
from enum import Enum
import asyncio

from .models import WorkflowStep


class WorkflowStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowEngine:
    """Manages human-in-the-loop workflows"""
    
    def __init__(self):
        self.steps: List[WorkflowStep] = []
        self.current_step: int = 0
        self.status = WorkflowStatus.PENDING
        self.context: Dict[str, Any] = {}
    
    def add_step(
        self,
        name: str,
        description: str,
        agent_name: str,
        requires_human_input: bool = False
    ) -> WorkflowStep:
        """Add a step to the workflow"""
        step = WorkflowStep(
            id=f"step_{len(self.steps)}",
            name=name,
            description=description,
            status="pending",
            agent_name=agent_name,
            requires_human_input=requires_human_input
        )
        self.steps.append(step)
        return step
    
    async def run(
        self,
        human_callback: Optional[Callable[[WorkflowStep], str]] = None
    ) -> bool:
        """Run the workflow"""
        self.status = WorkflowStatus.RUNNING
        
        for i, step in enumerate(self.steps):
            self.current_step = i
            step.status = "in_progress"
            
            # Execute agent
            # TODO: Call actual agent
            
            if step.requires_human_input and human_callback:
                step.status = "awaiting_input"
                human_input = human_callback(step)
                step.human_input = human_input
            
            step.status = "completed"
        
        self.status = WorkflowStatus.COMPLETED
        return True
    
    def pause(self) -> None:
        """Pause the workflow"""
        self.status = WorkflowStatus.PAUSED
    
    def resume(self) -> None:
        """Resume the workflow"""
        self.status = WorkflowStatus.RUNNING
    
    def get_progress(self) -> Dict[str, Any]:
        """Get workflow progress"""
        completed = sum(1 for s in self.steps if s.status == "completed")
        return {
            "total": len(self.steps),
            "completed": completed,
            "current": self.current_step,
            "status": self.status.value,
            "percent": (completed / len(self.steps) * 100) if self.steps else 0
        }
