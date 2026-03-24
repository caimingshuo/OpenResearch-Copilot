"""Base agent class"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from rich.console import Console

from ..core.config import Config


console = Console()


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, config: Config, name: str):
        self.config = config
        self.name = name
        self.memory: List[Dict[str, Any]] = []
    
    def log(self, message: str) -> None:
        """Log agent activity"""
        console.print(f"[dim][{self.name}][/dim] {message}")
    
    @abstractmethod
    async def run(self, **kwargs) -> Any:
        """Run the agent"""
        pass
    
    def _call_llm(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call LLM with the configured provider"""
        # TODO: Implement LLM calling
        provider = self.config.llm.provider
        
        if provider == "openai":
            return self._call_openai(prompt, system_prompt)
        elif provider == "ollama":
            return self._call_ollama(prompt, system_prompt)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def _call_openai(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call OpenAI API"""
        import openai
        
        client = openai.OpenAI(api_key=self.config.llm.api_key)
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = client.chat.completions.create(
            model=self.config.llm.model,
            messages=messages,
            temperature=self.config.llm.temperature,
            max_tokens=self.config.llm.max_tokens
        )
        
        return response.choices[0].message.content
    
    def _call_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call local Ollama"""
        import requests
        
        url = "http://localhost:11434/api/generate"
        
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        
        response = requests.post(url, json={
            "model": self.config.llm.local_model,
            "prompt": full_prompt,
            "stream": False
        })
        
        return response.json()["response"]
