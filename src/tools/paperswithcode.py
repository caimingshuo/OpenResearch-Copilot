"""Papers With Code tool for finding implementations"""

import requests
from typing import List, Dict, Optional, Any

from ..core.models import Paper


class PapersWithCodeTool:
    """Tool for interacting with Papers With Code"""
    
    def __init__(self):
        self.base_url = "https://paperswithcode.com/api/v1"
        self.headers = {
            "Accept": "application/json",
        }
    
    def find_implementation(self, paper_title: str) -> Optional[Dict[str, Any]]:
        """
        Find code implementation for a paper.
        
        Args:
            paper_title: Title of the paper
            
        Returns:
            Implementation information if found
        """
        # Search for the paper
        papers = self.search_papers(paper_title)
        
        if not papers:
            return None
        
        # Get the first match (most relevant)
        paper = papers[0]
        paper_id = paper.get("id")
        
        if not paper_id:
            return None
        
        # Get repositories for this paper
        repos = self.get_repositories(paper_id)
        
        if not repos:
            return None
        
        # Get the best repository (usually official or most stars)
        best_repo = repos[0]
        
        return {
            "paper_id": paper_id,
            "paper_title": paper.get("title"),
            "url": best_repo.get("url"),
            "stars": best_repo.get("stars", 0),
            "framework": best_repo.get("framework", "Unknown"),
            "is_official": best_repo.get("is_official", False),
            "description": best_repo.get("description", ""),
        }
    
    def search_papers(self, query: str, items_per_page: int = 10) -> List[Dict[str, Any]]:
        """
        Search for papers on Papers With Code.
        
        Args:
            query: Search query
            items_per_page: Number of results
            
        Returns:
            List of paper results
        """
        url = f"{self.base_url}/papers/"
        params = {
            "q": query,
            "items_per_page": items_per_page,
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
        except Exception as e:
            print(f"Error searching Papers With Code: {e}")
        
        return []
    
    def get_paper(self, paper_id: str) -> Optional[Dict[str, Any]]:
        """
        Get paper details by ID.
        
        Args:
            paper_id: Paper ID from Papers With Code
            
        Returns:
            Paper details
        """
        url = f"{self.base_url}/papers/{paper_id}/"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Error fetching paper: {e}")
        
        return None
    
    def get_repositories(self, paper_id: str) -> List[Dict[str, Any]]:
        """
        Get repositories for a paper.
        
        Args:
            paper_id: Paper ID from Papers With Code
            
        Returns:
            List of repositories
        """
        url = f"{self.base_url}/papers/{paper_id}/repositories/"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
        except Exception as e:
            print(f"Error fetching repositories: {e}")
        
        return []
    
    def get_sota_results(self, task: str, dataset: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get state-of-the-art results for a task.
        
        Args:
            task: Task name (e.g., "image-classification")
            dataset: Optional dataset filter
            
        Returns:
            List of SOTA results
        """
        # First, find the task
        task_id = self._get_task_id(task)
        if not task_id:
            return []
        
        url = f"{self.base_url}/benchmarks/"
        params = {"task": task_id}
        if dataset:
            params["dataset"] = dataset
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
        except Exception as e:
            print(f"Error fetching SOTA results: {e}")
        
        return []
    
    def get_datasets_for_paper(self, paper_id: str) -> List[Dict[str, Any]]:
        """
        Get datasets used in a paper.
        
        Args:
            paper_id: Paper ID from Papers With Code
            
        Returns:
            List of datasets
        """
        url = f"{self.base_url}/papers/{paper_id}/datasets/"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
        except Exception as e:
            print(f"Error fetching datasets: {e}")
        
        return []
    
    def get_methods_for_paper(self, paper_id: str) -> List[Dict[str, Any]]:
        """
        Get methods used in a paper.
        
        Args:
            paper_id: Paper ID from Papers With Code
            
        Returns:
            List of methods
        """
        url = f"{self.base_url}/papers/{paper_id}/methods/"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
        except Exception as e:
            print(f"Error fetching methods: {e}")
        
        return []
    
    def find_related_papers(self, paper: Paper, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Find related papers based on methods or tasks.
        
        Args:
            paper: Reference paper
            limit: Maximum number of results
            
        Returns:
            List of related papers
        """
        # Search by paper title first
        results = self.search_papers(paper.title, items_per_page=limit)
        
        if not results:
            return []
        
        # Get the paper ID
        paper_id = results[0].get("id")
        if not paper_id:
            return results
        
        # Get papers with similar methods
        related = []
        
        # Get methods and find other papers using them
        methods = self.get_methods_for_paper(paper_id)
        for method in methods[:3]:  # Check top 3 methods
            method_id = method.get("id")
            if method_id:
                url = f"{self.base_url}/methods/{method_id}/papers/"
                try:
                    response = requests.get(url, headers=self.headers, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        for p in data.get("results", [])[:5]:
                            if p.get("id") != paper_id:
                                related.append(p)
                except Exception:
                    pass
        
        return related[:limit]
    
    def _get_task_id(self, task_name: str) -> Optional[str]:
        """Get task ID from task name"""
        url = f"{self.base_url}/tasks/"
        params = {"q": task_name}
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                if results:
                    return results[0].get("id")
        except Exception:
            pass
        
        return None
