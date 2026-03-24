"""Configuration management"""

import os
from typing import Optional, List
from pathlib import Path
import yaml
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM configuration"""
    provider: str = "openai"  # openai, anthropic, ollama, openrouter
    model: str = "gpt-4"
    local_model: str = "llama3.1:8b"
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4000


class DomainConfig(BaseModel):
    """Domain-specific configuration"""
    enabled: List[str] = Field(default_factory=lambda: ["cv", "cg", "world_models"])
    cv_models: List[str] = Field(default_factory=list)
    cg_techniques: List[str] = Field(default_factory=list)


class ToolConfig(BaseModel):
    """Tool configuration"""
    arxiv: bool = True
    github: bool = True
    paperswithcode: bool = True
    semantic_scholar: bool = True
    github_token: Optional[str] = None


class ReproductionConfig(BaseModel):
    """Reproduction settings"""
    max_compute_hours: int = 24
    auto_install_deps: bool = False
    checkpoint_frequency: int = 5
    default_working_dir: str = "./reproductions"
    sandbox_mode: bool = True  # Run commands in sandbox


class Config(BaseModel):
    """Main configuration"""
    llm: LLMConfig = Field(default_factory=LLMConfig)
    domains: DomainConfig = Field(default_factory=DomainConfig)
    tools: ToolConfig = Field(default_factory=ToolConfig)
    reproduction: ReproductionConfig = Field(default_factory=ReproductionConfig)
    
    @classmethod
    def load(cls, path: str) -> "Config":
        """Load configuration from file"""
        path = Path(path)
        
        if not path.exists():
            # Try to load from environment or use defaults
            config = cls()
            config._load_from_env()
            return config
        
        with open(path, "r") as f:
            data = yaml.safe_load(f) or {}
        
        config = cls(**data)
        config._load_from_env()
        return config
    
    def _load_from_env(self) -> None:
        """Override with environment variables"""
        # LLM
        if os.getenv("OPENAI_API_KEY"):
            self.llm.provider = "openai"
            self.llm.api_key = os.getenv("OPENAI_API_KEY")
        if os.getenv("ANTHROPIC_API_KEY"):
            self.llm.provider = "anthropic"
            self.llm.api_key = os.getenv("ANTHROPIC_API_KEY")
        if os.getenv("OPENROUTER_API_KEY"):
            self.llm.provider = "openrouter"
            self.llm.api_key = os.getenv("OPENROUTER_API_KEY")
        
        # Tools
        if os.getenv("GITHUB_TOKEN"):
            self.tools.github_token = os.getenv("GITHUB_TOKEN")
    
    def save(self, path: str) -> None:
        """Save configuration to file"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "w") as f:
            yaml.dump(self.model_dump(), f, default_flow_style=False)
