#!/usr/bin/env python3
"""
Citation matching system using TF-IDF for topical relevance.
Injects real citations into generated academic text.
"""
import json
import re
from pathlib import Path
from typing import List, Dict, Tuple
from collections import Counter, defaultdict
import math

class CitationMatcher:
    """Match and inject relevant citations into academic text."""
    
    def __init__(self, citations_path: str):
        """Load citations database."""
        with open(citations_path, 'r') as f:
            self.citations = json.load(f)
        
        print(f"✅ Loaded {len(self.citations)} citations")
        
        # Build TF-IDF index
        self._build_index()
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization."""
        if not text:
            return []
        # Convert to lowercase, split on non-alphanumeric
        tokens = re.findall(r'\b\w+\b', text.lower())
        # Filter out very short tokens and common stopwords
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                     'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
                     'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                     'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that',
                     'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what',
                     'which', 'who', 'when', 'where', 'why', 'how'}
        return [t for t in tokens if len(t) > 2 and t not in stopwords]
    
    def _build_index(self):
        """Build TF-IDF index for all citations."""
        print("🔧 Building TF-IDF index...")
        
        # Document frequency
        self.df = defaultdict(int)
        self.doc_tokens = []
        
        for cite in self.citations:
            # Combine title, abstract, and topics for searchable text
            text = f"{cite.get('title', '')} {cite.get('abstract', '')} {' '.join(cite.get('topics', []))}"
            tokens = self._tokenize(text)
            self.doc_tokens.append(tokens)
            
            # Count document frequency
            for token in set(tokens):
                self.df[token] += 1
        
        # Compute IDF
        n_docs = len(self.citations)
        self.idf = {token: math.log(n_docs / (df + 1)) for token, df in self.df.items()}
        
        print(f"✅ Index built with {len(self.idf)} unique terms")
    
    def _compute_tfidf(self, tokens: List[str]) -> Dict[str, float]:
        """Compute TF-IDF vector for tokens."""
        tf = Counter(tokens)
        tfidf = {}
        for token, count in tf.items():
            if token in self.idf:
                tfidf[token] = count * self.idf[token]
        return tfidf
    
    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Compute cosine similarity between two TF-IDF vectors."""
        if not vec1 or not vec2:
            return 0.0
        
        # Dot product
        dot = sum(vec1.get(k, 0) * vec2.get(k, 0) for k in set(vec1.keys()) | set(vec2.keys()))
        
        # Magnitudes
        mag1 = math.sqrt(sum(v * v for v in vec1.values()))
        mag2 = math.sqrt(sum(v * v for v in vec2.values()))
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        return dot / (mag1 * mag2)
    
    def find_relevant_citations(self, text: str, n: int = 10) -> List[Dict]:
        """Find n most relevant citations for given text."""
        query_tokens = self._tokenize(text)
        query_tfidf = self._compute_tfidf(query_tokens)
        
        # Compute similarity with each citation
        scores = []
        for idx, doc_tokens in enumerate(self.doc_tokens):
            doc_tfidf = self._compute_tfidf(doc_tokens)
            score = self._cosine_similarity(query_tfidf, doc_tfidf)
            scores.append((score, idx))
        
        # Sort by score and take top n
        scores.sort(reverse=True)
        top_citations = [self.citations[idx] for score, idx in scores[:n] if score > 0]
        
        return top_citations
    
    def format_apa_citation(self, cite: Dict) -> str:
        """Format citation in APA style."""
        authors = cite.get('authors', [])
        year = cite.get('year', 'n.d.')
        title = cite.get('title', 'Untitled')
        journal = cite.get('journal', '')
        doi = cite.get('doi', '')
        
        # Format authors (APA style)
        if not authors:
            author_str = "Unknown"
        elif len(authors) == 1:
            author_str = authors[0]
        elif len(authors) == 2:
            author_str = f"{authors[0]} & {authors[1]}"
        else:
            # For 3+ authors, use first author et al. in text, but full list in references
            author_str = f"{authors[0]}, {authors[1]}, & {authors[2]}"
            if len(authors) > 3:
                other_authors = ', '.join(authors[3:])
                author_str = f"{authors[0]}, {authors[1]}, {authors[2]}, {other_authors}"
        
        # Build reference
        ref = f"{author_str} ({year}). {title}."
        if journal:
            ref += f" *{journal}*."
        if doi:
            ref += f" https://doi.org/{doi}"
        
        return ref
    
    def format_inline_citation(self, cite: Dict) -> str:
        """Format inline citation (Author, Year)."""
        authors = cite.get('authors', [])
        year = cite.get('year', 'n.d.')
        
        if not authors:
            return f"(Unknown, {year})"
        elif len(authors) == 1:
            return f"({authors[0].split()[-1]}, {year})"
        elif len(authors) == 2:
            return f"({authors[0].split()[-1]} & {authors[1].split()[-1]}, {year})"
        else:
            # 3+ authors: use et al.
            return f"({authors[0].split()[-1]} et al., {year})"
    
    def inject_citations(self, text: str, n_citations: int = 8) -> Tuple[str, str]:
        """
        Inject citations into text and generate references section.
        
        Returns:
            (text_with_citations, references_section)
        """
        # Find relevant citations
        relevant = self.find_relevant_citations(text, n=n_citations)
        
        if not relevant:
            return text, "\nReferences\n\nNo references found.\n"
        
        # Split text into sentences
        sentences = re.split(r'([.!?]+)', text)
        result_sentences = []
        used_citations = []
        
        # Inject citations strategically
        # Place citations after key sentences (avoid first and last)
        citation_positions = []
        sentence_count = len([s for s in sentences if len(s.strip()) > 10])
        
        if sentence_count > 2:
            # Distribute citations evenly through the middle of the text
            step = max(2, sentence_count // min(n_citations, len(relevant)))
            for i in range(1, sentence_count - 1, step):
                citation_positions.append(i)
        
        sentence_idx = 0
        cite_idx = 0
        
        for i, part in enumerate(sentences):
            result_sentences.append(part)
            
            # Check if this is the end of a sentence
            if part.strip() in ['.', '!', '?']:
                # Insert citation if at a designated position
                if sentence_idx in citation_positions and cite_idx < len(relevant):
                    citation = relevant[cite_idx]
                    if citation not in used_citations:
                        inline = self.format_inline_citation(citation)
                        result_sentences.append(f" {inline}")
                        used_citations.append(citation)
                        cite_idx += 1
                sentence_idx += 1
        
        # Build references section
        references = "\n\nReferences\n\n"
        for cite in used_citations:
            references += self.format_apa_citation(cite) + "\n\n"
        
        text_with_citations = ''.join(result_sentences)
        
        return text_with_citations, references
    
    def add_citations_to_paper(self, paper_text: str, n_citations: int = 8) -> str:
        """Complete pipeline: inject citations and add references."""
        # Check if paper already has references section
        if "References" in paper_text or "REFERENCES" in paper_text:
            print("⚠️  Paper already has References section, skipping...")
            return paper_text
        
        # Inject citations
        text_with_cites, refs = self.inject_citations(paper_text, n_citations)
        
        # Combine
        full_paper = text_with_cites + refs
        
        print(f"✅ Injected {len([c for c in full_paper if c == '('])} citations")
        
        return full_paper


def main():
    """Test the citation matcher."""
    project_dir = Path.home() / "Projects" / "boring-papers"
    citations_path = project_dir / "data" / "citations.json"
    
    matcher = CitationMatcher(str(citations_path))
    
    # Test text
    test_text = """
    The process of purchasing footwear in retail environments represents a complex 
    behavioral phenomenon. Consumer decision-making in shopping mall contexts involves 
    multiple cognitive and emotional factors. The physical environment of retail spaces 
    influences shopping behavior significantly. Transportation to and from shopping 
    venues constitutes an important aspect of the overall retail experience.
    """
    
    print(f"\n📝 Test text:\n{test_text}\n")
    
    result = matcher.add_citations_to_paper(test_text, n_citations=5)
    
    print(f"\n📚 Result with citations:\n{result}")


if __name__ == "__main__":
    main()
