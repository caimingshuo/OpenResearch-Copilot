"""Code repository exploration agent"""

from typing import Dict, List, Optional
import requests
from ..core.models import Paper
from .base import BaseAgent


class CodeExplorerAgent(BaseAgent):
    """Agent for exploring and understanding code repositories"""
    
    def __init__(self, config):
        super().__init__(config, "CodeExplorer")
    
    async def run(self, repo_url: str, **kwargs) -> Dict:
        """Run the code explorer agent (async interface)"""
        return self.analyze_repository(repo_url)
    
    def analyze_repository(self, repo_url: str) -> Dict:
        """
        Analyze a GitHub repository.
        
        Returns:
            Dictionary with analysis results
        """
        self.log(f"Analyzing repository: {repo_url}")
        
        # Parse GitHub URL
        owner, repo = self._parse_github_url(repo_url)
        if not owner or not repo:
            return {"error": "Invalid GitHub URL"}
        
        # Fetch repo info
        result = {
            "url": repo_url,
            "structure": self._get_repo_structure(owner, repo),
            "readme": self._get_readme(owner, repo),
            "dependencies": self._get_dependencies(owner, repo),
            "entry_points": [],
            "key_files": [],
        }
        
        # Identify entry points
        result["entry_points"] = self._find_entry_points(result["structure"])
        
        return result
    
    def _parse_github_url(self, url: str) -> tuple:
        """Parse GitHub owner/repo from URL"""
        parts = url.replace("https://github.com/", "").replace("http://github.com/", "").split("/")
        if len(parts) >= 2:
            return parts[0], parts[1]
        return None, None
    
    def _get_repo_structure(self, owner: str, repo: str) -> List[Dict]:
        """Get repository file structure"""
        url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/main?recursive=1"
        
        try:
            headers = {}
            if self.config.tools.github_token:
                headers["Authorization"] = f"token {self.config.tools.github_token}"
            
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                return [
                    {"path": item["path"], "type": item["type"]}
                    for item in data.get("tree", [])
                ]
        except Exception as e:
            self.log(f"Error fetching structure: {e}")
        
        return []
    
    def _get_readme(self, owner: str, repo: str) -> Optional[str]:
        """Fetch README content"""
        url = f"https://api.github.com/repos/{owner}/{repo}/readme"
        
        try:
            headers = {}
            if self.config.tools.github_token:
                headers["Authorization"] = f"token {self.config.tools.github_token}"
            
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                import base64
                data = response.json()
                return base64.b64decode(data["content"]).decode("utf-8")
        except Exception as e:
            self.log(f"Error fetching README: {e}")
        
        return None
    
    def _get_dependencies(self, owner: str, repo: str) -> Dict[str, List[str]]:
        """Extract dependencies from requirements.txt, setup.py, etc."""
        dependencies = {
            "python": [],
            "cuda": False,
            "frameworks": [],
        }
        
        # TODO: Implement proper dependency parsing
        
        return dependencies
    
    def _find_entry_points(self, structure: List[Dict]) -> List[str]:
        """Find main entry points (train.py, demo.py, etc.)"""
        entry_points = []
        
        for item in structure:
            path = item["path"]
            if item["type"] == "blob":
                if any(name in path.lower() for name in ["train", "main", "demo", "run", "experiment"]):
                    if path.endswith(".py"):
                        entry_points.append(path)
        
        return entry_points[:5]  # Top 5 candidates
    
    def map_code_to_paper(self, repo_analysis: Dict, paper: Paper) -> Dict:
        """Map code structure to paper sections"""
        self.log("Mapping code to paper")
        
        # TODO: Implement paper-to-code mapping
        return {
            "model_implementation": None,
            "training_code": None,
            "evaluation_code": None,
            "data_loading": None,
        }
    
    def extract_hyperparameters(self, repo_url: str) -> Dict:
        """Extract hyperparameters from config files"""
        self.log("Extracting hyperparameters")
        
        # TODO: Parse config files (YAML, JSON, Python)
        return {}
