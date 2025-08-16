import re
import spacy
from typing import List, Dict, Tuple, Optional
import requests
from dataclasses import dataclass
import asyncio
import aiohttp
from urllib.parse import quote

@dataclass
class Citation:
    """Represents a extracted citation"""
    title: Optional[str]
    authors: List[str]
    year: Optional[int]
    venue: Optional[str]
    raw_text: str
    arxiv_id: Optional[str] = None
    doi: Optional[str] = None
    context: Optional[str] = None  # Where it appears in the paper

class CitationExtractor:
    """Extract citations from academic papers and resolve them to paper IDs"""
    
    def __init__(self):
        # Load spaCy model for NLP processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Please install spacy english model: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_citations_from_text(self, text: str) -> List[Citation]:
        """Extract citations from full paper text"""
        citations = []
        
        # Extract citations from references section
        references_citations = self._extract_from_references(text)
        citations.extend(references_citations)
        
        # Extract in-text citations
        inline_citations = self._extract_inline_citations(text)
        citations.extend(inline_citations)
        
        # Remove duplicates and merge information
        citations = self._merge_duplicate_citations(citations)
        
        return citations
    
    def _extract_from_references(self, text: str) -> List[Citation]:
        """Extract citations from the references/bibliography section"""
        citations = []
        
        # Find references section
        refs_pattern = r"(?i)(references|bibliography)\s*\n(.*?)(?=\n\s*(?:appendix|acknowledgments?|$))"
        refs_match = re.search(refs_pattern, text, re.DOTALL)
        
        if not refs_match:
            return citations
        
        references_text = refs_match.group(2)
        
        # Split individual references (usually numbered or bullet points)
        ref_entries = re.split(r'\n\s*(?:\[\d+\]|\d+\.|\•)', references_text)
        
        for entry in ref_entries:
            if len(entry.strip()) < 20:  # Skip short entries
                continue
                
            citation = self._parse_reference_entry(entry.strip())
            if citation:
                citations.append(citation)
        
        return citations
    
    def _parse_reference_entry(self, entry: str) -> Optional[Citation]:
        """Parse a single reference entry"""
        # Extract arXiv ID
        arxiv_match = re.search(r'arXiv:(\d+\.\d+)', entry)
        arxiv_id = arxiv_match.group(1) if arxiv_match else None
        
        # Extract DOI
        doi_match = re.search(r'doi:([^\s]+)', entry, re.IGNORECASE)
        doi = doi_match.group(1) if doi_match else None
        
        # Extract year
        year_match = re.search(r'\b(19|20)\d{2}\b', entry)
        year = int(year_match.group(0)) if year_match else None
        
        # Extract title (usually in quotes or italics)
        title_patterns = [
            r'"([^"]+)"',  # Quoted titles
            r"'([^']+)'",  # Single quoted
            r'\*([^*]+)\*',  # Italic markdown
            r'_([^_]+)_',   # Underscore italic
        ]
        
        title = None
        for pattern in title_patterns:
            match = re.search(pattern, entry)
            if match and len(match.group(1)) > 10:  # Reasonable title length
                title = match.group(1).strip()
                break
        
        # Extract authors (before year or title)
        authors = self._extract_authors(entry)
        
        # Extract venue
        venue = self._extract_venue(entry)
        
        return Citation(
            title=title,
            authors=authors,
            year=year,
            venue=venue,
            raw_text=entry,
            arxiv_id=arxiv_id,
            doi=doi
        )
    
    def _extract_authors(self, entry: str) -> List[str]:
        """Extract author names from reference entry"""
        authors = []
        
        # Common patterns for author names
        # Pattern: "LastName, FirstName" or "FirstName LastName"
        author_patterns = [
            r'\b([A-Z][a-z]+(?:-[A-Z][a-z]+)*),\s+([A-Z]\.?\s*)+',  # Last, First
            r'\b([A-Z]\.?\s*)+([A-Z][a-z]+(?:-[A-Z][a-z]+)*)',      # First Last
        ]
        
        # Take first few words as potential authors (before year or title)
        words = entry.split()[:10]  # Look at first 10 words
        author_text = ' '.join(words)
        
        for pattern in author_patterns:
            matches = re.finditer(pattern, author_text)
            for match in matches:
                if len(match.group(0)) > 3:  # Reasonable author name length
                    authors.append(match.group(0).strip())
        
        return authors[:5]  # Limit to 5 authors
    
    def _extract_venue(self, entry: str) -> Optional[str]:
        """Extract publication venue from reference entry"""
        # Common conference/journal patterns
        venue_keywords = [
            'proceedings', 'conference', 'workshop', 'journal', 'transactions',
            'ieee', 'acm', 'nips', 'icml', 'iclr', 'neurips', 'aaai', 'ijcai',
            'nature', 'science', 'cell', 'plos'
        ]
        
        for keyword in venue_keywords:
            if keyword.lower() in entry.lower():
                # Extract text around the keyword
                pattern = rf'\b[^.]*{keyword}[^.]*\b'
                match = re.search(pattern, entry, re.IGNORECASE)
                if match:
                    return match.group(0).strip()
        
        return None
    
    def _extract_inline_citations(self, text: str) -> List[Citation]:
        """Extract inline citations like [1], (Smith et al., 2020)"""
        citations = []
        
        # Pattern for author-year citations
        author_year_pattern = r'\(([A-Z][a-z]+(?:\s+et\s+al\.)?),?\s+(\d{4})\)'
        matches = re.finditer(author_year_pattern, text)
        
        for match in matches:
            author = match.group(1)
            year = int(match.group(2))
            context = self._get_citation_context(text, match.start(), match.end())
            
            citations.append(Citation(
                title=None,
                authors=[author],
                year=year,
                venue=None,
                raw_text=match.group(0),
                context=context
            ))
        
        return citations
    
    def _get_citation_context(self, text: str, start: int, end: int, window: int = 200) -> str:
        """Get context around citation for better understanding"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end].strip()
    
    def _merge_duplicate_citations(self, citations: List[Citation]) -> List[Citation]:
        """Merge citations that refer to the same paper"""
        merged = {}
        
        for citation in citations:
            # Create a key for deduplication
            key_parts = []
            if citation.arxiv_id:
                key_parts.append(f"arxiv:{citation.arxiv_id}")
            if citation.doi:
                key_parts.append(f"doi:{citation.doi}")
            if citation.title:
                # Normalize title for comparison
                normalized_title = re.sub(r'\W+', '', citation.title.lower())
                key_parts.append(f"title:{normalized_title}")
            if citation.authors and citation.year:
                author_key = citation.authors[0].lower().replace(' ', '') if citation.authors else ""
                key_parts.append(f"author_year:{author_key}_{citation.year}")
            
            key = "_".join(key_parts) if key_parts else citation.raw_text
            
            if key in merged:
                # Merge information from duplicate citations
                existing = merged[key]
                if not existing.title and citation.title:
                    existing.title = citation.title
                if not existing.venue and citation.venue:
                    existing.venue = citation.venue
                if citation.authors:
                    existing.authors.extend(citation.authors)
                    existing.authors = list(set(existing.authors))  # Remove duplicates
            else:
                merged[key] = citation
        
        return list(merged.values())
    
    async def resolve_citations_to_papers(self, citations: List[Citation]) -> List[Dict]:
        """Resolve citations to actual paper records using external APIs"""
        resolved_papers = []
        
        # Use Semantic Scholar API for resolution
        async with aiohttp.ClientSession() as session:
            for citation in citations:
                paper_data = await self._resolve_single_citation(session, citation)
                if paper_data:
                    resolved_papers.append(paper_data)
        
        return resolved_papers
    
    async def _resolve_single_citation(self, session: aiohttp.ClientSession, citation: Citation) -> Optional[Dict]:
        """Resolve a single citation using Semantic Scholar API"""
        base_url = "https://api.semanticscholar.org/graph/v1/paper"
        
        # Try different resolution methods
        # 1. Try arXiv ID
        if citation.arxiv_id:
            try:
                async with session.get(f"{base_url}/arXiv:{citation.arxiv_id}") as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._format_semantic_scholar_response(data, citation)
            except:
                pass
        
        # 2. Try DOI
        if citation.doi:
            try:
                async with session.get(f"{base_url}/DOI:{citation.doi}") as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._format_semantic_scholar_response(data, citation)
            except:
                pass
        
        # 3. Try title search
        if citation.title and len(citation.title) > 10:
            try:
                search_url = f"{base_url}/search"
                params = {
                    "query": citation.title,
                    "limit": 1,
                    "fields": "title,authors,year,venue,abstract,citationCount"
                }
                async with session.get(search_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get("data") and len(data["data"]) > 0:
                            paper_data = data["data"][0]
                            return self._format_semantic_scholar_response(paper_data, citation)
            except:
                pass
        
        return None
    
    def _format_semantic_scholar_response(self, data: Dict, original_citation: Citation) -> Dict:
        """Format Semantic Scholar API response to our paper format"""
        return {
            "title": data.get("title"),
            "authors": [author.get("name", "") for author in data.get("authors", [])],
            "abstract": data.get("abstract"),
            "year": data.get("year"),
            "venue": data.get("venue"),
            "citation_count": data.get("citationCount", 0),
            "external_ids": data.get("externalIds", {}),
            "original_citation": original_citation,
            "semantic_scholar_id": data.get("paperId")
        }
