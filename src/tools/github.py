"""GitHub tool for exploring repositories"""

import os
import re
import base64
import requests
from typing import List, Dict, Optional, Any
from urllib.parse import urlparse


class GitHubTool:
    """Tool for interacting with GitHub repositories"""
    
    def __init__(self, token: Optional[str] = None):
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.base_url = "https://api.github.com"
        self.headers = {}
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
    
    def get_repo_info(self, repo_url: str) -> Dict[str, Any]:
        """
        Get repository information.
        
        Args:
            repo_url: GitHub repository URL
            
        Returns:
            Repository information
        """
        owner, repo = self._parse_url(repo_url)
        if not owner or not repo:
            raise ValueError(f"Invalid GitHub URL: {repo_url}")
        
        url = f"{self.base_url}/repos/{owner}/{repo}"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code != 200:
            raise ValueError(f"Failed to fetch repo info: {response.status_code}")
        
        data = response.json()
        return {
            "name": data["name"],
            "full_name": data["full_name"],
            "description": data["description"],
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "language": data["language"],
            "topics": data.get("topics", []),
            "created_at": data["created_at"],
            "updated_at": data["updated_at"],
            "default_branch": data["default_branch"],
            "license": data.get("license", {}).get("name") if data.get("license") else None,
            "homepage": data["homepage"],
        }
    
    def get_file_content(self, repo_url: str, file_path: str, ref: str = "main") -> Optional[str]:
        """
        Get content of a file from a repository.
        
        Args:
            repo_url: GitHub repository URL
            file_path: Path to file within the repository
            ref: Branch or commit SHA
            
        Returns:
            File content as string
        """
        owner, repo = self._parse_url(repo_url)
        if not owner or not repo:
            return None
        
        # Try main branch first, then master if that fails
        for branch in [ref, "main", "master"]:
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{file_path}?ref={branch}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                if "content" in data:
                    return base64.b64decode(data["content"]).decode("utf-8")
        
        return None
    
    def get_readme(self, repo_url: str) -> Optional[str]:
        """
        Get README content from a repository.
        
        Args:
            repo_url: GitHub repository URL
            
        Returns:
            README content as string
        """
        owner, repo = self._parse_url(repo_url)
        if not owner or not repo:
            return None
        
        url = f"{self.base_url}/repos/{owner}/{repo}/readme"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code == 200:
            data = response.json()
            if "content" in data:
                return base64.b64decode(data["content"]).decode("utf-8")
        
        return None
    
    def get_repo_structure(
        self,
        repo_url: str,
        ref: str = "main",
        recursive: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Get repository file structure.
        
        Args:
            repo_url: GitHub repository URL
            ref: Branch or commit SHA
            recursive: Whether to get full recursive tree
            
        Returns:
            List of file/directory entries
        """
        owner, repo = self._parse_url(repo_url)
        if not owner or not repo:
            return []
        
        # Try to get the tree
        for branch in [ref, "main", "master"]:
            url = f"{self.base_url}/repos/{owner}/{repo}/git/trees/{branch}"
            if recursive:
                url += "?recursive=1"
            
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                tree = data.get("tree", [])
                return [
                    {
                        "path": item["path"],
                        "type": item["type"],
                        "size": item.get("size"),
                    }
                    for item in tree
                ]
        
        return []
    
    def find_python_files(self, repo_url: str, ref: str = "main") -> List[str]:
        """
        Find all Python files in a repository.
        
        Args:
            repo_url: GitHub repository URL
            ref: Branch or commit SHA
            
        Returns:
            List of Python file paths
        """
        structure = self.get_repo_structure(repo_url, ref)
        return [
            item["path"]
            for item in structure
            if item["type"] == "blob" and item["path"].endswith(".py")
        ]
    
    def find_requirements_files(self, repo_url: str, ref: str = "main") -> List[str]:
        """
        Find requirements files in a repository.
        
        Args:
            repo_url: GitHub repository URL
            ref: Branch or commit SHA
            
        Returns:
            List of requirements file paths
        """
        structure = self.get_repo_structure(repo_url, ref)
        req_patterns = ["requirements", "setup.py", "pyproject.toml", "environment.yml", "Pipfile"]
        
        return [
            item["path"]
            for item in structure
            if item["type"] == "blob" and any(p in item["path"] for p in req_patterns)
        ]
    
    def get_dependencies(self, repo_url: str) -> Dict[str, List[str]]:
        """
        Extract dependencies from a repository.
        
        Args:
            repo_url: GitHub repository URL
            
        Returns:
            Dictionary of dependency information
        """
        deps = {
            "python": [],
            "frameworks": [],
            "cuda": False,
        }
        
        # Check requirements.txt
        req_content = self.get_file_content(repo_url, "requirements.txt")
        if req_content:
            deps["python"] = self._parse_requirements(req_content)
        
        # Check setup.py
        setup_content = self.get_file_content(repo_url, "setup.py")
        if setup_content:
            deps["python"].extend(self._extract_setup_deps(setup_content))
        
        # Check pyproject.toml
        pyproject_content = self.get_file_content(repo_url, "pyproject.toml")
        if pyproject_content:
            deps["python"].extend(self._extract_pyproject_deps(pyproject_content))
        
        # Identify frameworks
        all_deps = " ".join(deps["python"]).lower()
        frameworks = []
        if "torch" in all_deps or "pytorch" in all_deps:
            frameworks.append("PyTorch")
        if "tensorflow" in all_deps:
            frameworks.append("TensorFlow")
        if "jax" in all_deps:
            frameworks.append("JAX")
        if "keras" in all_deps:
            frameworks.append("Keras")
        deps["frameworks"] = frameworks
        
        # Check for CUDA
        if "cuda" in all_deps or "cupy" in all_deps:
            deps["cuda"] = True
        
        # Remove duplicates
        deps["python"] = list(set(deps["python"]))
        
        return deps
    
    def search_code(
        self,
        repo_url: str,
        query: str,
        language: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for code within a repository.
        
        Args:
            repo_url: GitHub repository URL
            query: Search query
            language: Filter by programming language
            
        Returns:
            List of search results
        """
        owner, repo = self._parse_url(repo_url)
        if not owner or not repo:
            return []
        
        # Note: This requires the repo to be indexed by GitHub's search
        # For code search, we use the search API
        q = f"{query} repo:{owner}/{repo}"
        if language:
            q += f" language:{language}"
        
        url = f"{self.base_url}/search/code"
        response = requests.get(url, headers=self.headers, params={"q": q})
        
        if response.status_code == 200:
            data = response.json()
            return [
                {
                    "path": item["path"],
                    "url": item["html_url"],
                    "repository": item["repository"]["full_name"],
                }
                for item in data.get("items", [])
            ]
        
        return []
    
    def _parse_url(self, url: str) -> tuple:
        """Parse GitHub URL to get owner and repo"""
        # Remove trailing .git if present
        url = url.rstrip("/").replace(".git", "")
        
        # Handle github.com URLs
        if "github.com" in url:
            parsed = urlparse(url)
            path_parts = parsed.path.strip("/").split("/")
            if len(path_parts) >= 2:
                return path_parts[0], path_parts[1]
        
        return None, None
    
    def _parse_requirements(self, content: str) -> List[str]:
        """Parse requirements.txt content"""
        deps = []
        for line in content.split("\n"):
            line = line.strip()
            if line and not line.startswith("#"):
                # Extract package name (remove version specifiers)
                match = re.match(r'^([a-zA-Z0-9_-]+)', line)
                if match:
                    deps.append(match.group(1))
        return deps
    
    def _extract_setup_deps(self, content: str) -> List[str]:
        """Extract dependencies from setup.py"""
        deps = []
        # Look for install_requires
        pattern = r'install_requires\s*=\s*\[(.*?)\]'
        match = re.search(pattern, content, re.DOTALL)
        if match:
            deps_str = match.group(1)
            # Extract quoted strings
            deps = re.findall(r'["\']([a-zA-Z0-9_-]+)', deps_str)
        return deps
    
    def _extract_pyproject_deps(self, content: str) -> List[str]:
        """Extract dependencies from pyproject.toml"""
        deps = []
        # Simple regex-based extraction - could use toml library for better parsing
        # Look for dependencies = [...]
        pattern = r'dependencies\s*=\s*\[(.*?)\]'
        match = re.search(pattern, content, re.DOTALL)
        if match:
            deps_str = match.group(1)
            deps = re.findall(r'["\']([a-zA-Z0-9_-]+)', deps_str)
        return deps
