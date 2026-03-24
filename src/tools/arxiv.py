"""arXiv tool for fetching papers"""

import re
import requests
from typing import List, Optional, Dict, Any
from datetime import datetime
import arxiv

from ..core.models import Paper, PaperSource, Author


class ArxivTool:
    """Tool for interacting with arXiv"""
    
    def __init__(self):
        self.client = arxiv.Client()
    
    def fetch_paper(self, source: str) -> Paper:
        """
        Fetch a paper from arXiv.
        
        Args:
            source: arXiv URL or ID (e.g., "arXiv:2401.12345" or "https://arxiv.org/abs/2401.12345")
            
        Returns:
            Paper object
        """
        # Extract arXiv ID
        arxiv_id = self._extract_arxiv_id(source)
        if not arxiv_id:
            raise ValueError(f"Could not extract arXiv ID from: {source}")
        
        # Search for the paper
        search = arxiv.Search(id_list=[arxiv_id])
        results = list(self.client.results(search))
        
        if not results:
            raise ValueError(f"Paper not found on arXiv: {arxiv_id}")
        
        result = results[0]
        
        # Convert to Paper model
        return Paper(
            id=f"arxiv:{arxiv_id}",
            title=result.title,
            authors=[Author(name=str(a)) for a in result.authors],
            abstract=result.summary,
            url=result.entry_id,
            source=PaperSource.ARXIV,
            pdf_url=result.pdf_url,
            publication_date=result.published,
            keywords=result.categories,
            metadata={
                "arxiv_id": arxiv_id,
                "primary_category": result.primary_category,
                "comment": result.comment,
            }
        )
    
    def search(
        self,
        query: str,
        max_results: int = 10,
        sort_by: str = "relevance"
    ) -> List[Paper]:
        """
        Search for papers on arXiv.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            sort_by: Sort order (relevance, lastUpdatedDate, submittedDate)
            
        Returns:
            List of Paper objects
        """
        sort_criteria = {
            "relevance": arxiv.SortCriterion.Relevance,
            "lastUpdatedDate": arxiv.SortCriterion.LastUpdatedDate,
            "submittedDate": arxiv.SortCriterion.SubmittedDate,
        }
        
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=sort_criteria.get(sort_by, arxiv.SortCriterion.Relevance)
        )
        
        papers = []
        for result in self.client.results(search):
            papers.append(Paper(
                id=f"arxiv:{result.get_short_id()}",
                title=result.title,
                authors=[Author(name=str(a)) for a in result.authors],
                abstract=result.summary,
                url=result.entry_id,
                source=PaperSource.ARXIV,
                pdf_url=result.pdf_url,
                publication_date=result.published,
                keywords=result.categories,
            ))
        
        return papers
    
    def search_similar(self, paper: Paper, limit: int = 10) -> List[Paper]:
        """
        Find papers similar to the given paper.
        
        Args:
            paper: Reference paper
            limit: Maximum number of results
            
        Returns:
            List of similar papers
        """
        # Build query from paper keywords and title
        query_parts = []
        
        # Add primary category if available
        if paper.metadata and "primary_category" in paper.metadata:
            query_parts.append(f"cat:{paper.metadata['primary_category']}")
        
        # Add keywords from title
        title_keywords = self._extract_keywords(paper.title)
        for kw in title_keywords[:5]:  # Top 5 keywords
            query_parts.append(kw)
        
        query = " AND ".join(query_parts) if query_parts else paper.title
        
        return self.search(query, max_results=limit)
    
    def extract_github_link(self, arxiv_url: str) -> Optional[str]:
        """
        Try to extract GitHub link from arXiv abstract or comments.
        
        Args:
            arxiv_url: arXiv paper URL
            
        Returns:
            GitHub URL if found, None otherwise
        """
        # GitHub URL pattern
        github_pattern = r'https?://github\.com/[a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+'
        
        try:
            # This is a simplified version - in practice, we'd fetch the abstract page
            # and search for GitHub links
            response = requests.get(arxiv_url.replace('/abs/', '/abs/'), timeout=10)
            if response.status_code == 200:
                matches = re.findall(github_pattern, response.text)
                return matches[0] if matches else None
        except Exception:
            pass
        
        return None
    
    def _extract_arxiv_id(self, source: str) -> Optional[str]:
        """Extract arXiv ID from various formats"""
        # Handle arXiv:XXXX.XXXXX format (case insensitive)
        if source.lower().startswith("arxiv:"):
            return source[6:].strip()
        
        # Handle https://arxiv.org/abs/XXXX.XXXXX format
        abs_match = re.search(r'arxiv\.org/abs/(\d+\.\d+)', source)
        if abs_match:
            return abs_match.group(1)
        
        # Handle https://arxiv.org/pdf/XXXX.XXXXX.pdf format
        pdf_match = re.search(r'arxiv\.org/pdf/(\d+\.\d+)', source)
        if pdf_match:
            return pdf_match.group(1)
        
        # If it's just the ID format (e.g., 2401.12345)
        if re.match(r'^\d+\.\d+$', source.strip()):
            return source.strip()
        
        return None
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        # Simple keyword extraction - in practice, could use NLP
        words = text.lower().split()
        # Filter out common words and short words
        stopwords = {"the", "a", "an", "in", "on", "at", "of", "for", "and", "or", "with"}
        keywords = [w for w in words if len(w) > 3 and w not in stopwords]
        return list(set(keywords))  # Remove duplicates
    
    def download_pdf(self, paper: Paper, output_path: str) -> str:
        """
        Download PDF of a paper.
        
        Args:
            paper: Paper object
            output_path: Where to save the PDF
            
        Returns:
            Path to downloaded file
        """
        if not paper.pdf_url:
            raise ValueError("No PDF URL available")
        
        import urllib.request
        urllib.request.urlretrieve(paper.pdf_url, output_path)
        return output_path
