#!/usr/bin/env python3
"""
Pull real academic citations from OpenAlex API.
Free, no API key required.
"""

import requests
import json
import time
from pathlib import Path

# Search topics for mundane research areas
SEARCH_TOPICS = [
    "consumer behavior shopping",
    "food preparation cooking",
    "pedestrian transportation commuting",
    "decision fatigue",
    "retail environment",
    "household chores",
    "waiting time queue",
    "footwear purchase",
    "grocery shopping behavior",
    "laundry textile care",
    "parking behavior",
    "coffee consumption",
    "daily routines",
    "consumer decision making",
    "food choice",
    "clothing selection",
    "public transportation",
    "supermarket design",
    "meal planning",
    "household organization"
]

BASE_URL = "https://api.openalex.org/works"

def fetch_papers_for_topic(topic, per_page=50):
    """Fetch papers from OpenAlex for a given topic."""
    params = {
        'filter': 'is_oa:true,language:en',
        'search': topic,
        'per_page': per_page,
        'mailto': 'research@example.com'  # Polite pool access
    }
    
    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching {topic}: {e}")
        return None

def extract_citation_info(work):
    """Extract relevant citation information from OpenAlex work."""
    if not work:
        return None
    
    # Extract authors
    authors = []
    if work.get('authorships'):
        for authorship in work.get('authorships', [])[:5]:  # Max 5 authors
            if authorship and authorship.get('author', {}) and authorship['author'].get('display_name'):
                authors.append(authorship['author']['display_name'])
    
    # Extract abstract (first 200 chars)
    abstract = ""
    if work.get('abstract_inverted_index'):
        try:
            # Reconstruct abstract from inverted index
            inv_index = work['abstract_inverted_index']
            words = {}
            for word, positions in inv_index.items():
                if positions:
                    for pos in positions:
                        words[pos] = word
            if words:
                abstract_full = ' '.join([words[i] for i in sorted(words.keys())])
                abstract = abstract_full[:200] if len(abstract_full) > 200 else abstract_full
        except Exception:
            pass
    
    # Extract publication info
    pub_year = work.get('publication_year', 'n.d.')
    title = work.get('title', 'Untitled')
    doi = work.get('doi', '') or ''
    if doi:
        doi = doi.replace('https://doi.org/', '')
    
    # Get journal/source
    journal = "Unknown"
    primary_location = work.get('primary_location')
    if primary_location and isinstance(primary_location, dict):
        source = primary_location.get('source')
        if source and isinstance(source, dict):
            journal = source.get('display_name', 'Unknown')
    
    # Get topics/concepts
    topics = []
    if work.get('concepts'):
        topics = [c.get('display_name', '') for c in work.get('concepts', [])[:5] if c]
    
    return {
        'authors': authors,
        'year': pub_year,
        'title': title,
        'journal': journal,
        'doi': doi,
        'topics': topics,
        'abstract': abstract
    }

def main():
    """Pull citations and save to data/citations.json."""
    print("🔍 Fetching citations from OpenAlex...")
    print(f"Topics to search: {len(SEARCH_TOPICS)}")
    
    all_citations = []
    seen_dois = set()
    
    for i, topic in enumerate(SEARCH_TOPICS, 1):
        print(f"\n[{i}/{len(SEARCH_TOPICS)}] Searching: {topic}")
        
        data = fetch_papers_for_topic(topic, per_page=100)
        
        if data and data.get('results'):
            results = data['results']
            print(f"  Found {len(results)} papers")
            
            for work in results:
                # Skip if we've seen this DOI
                doi = work.get('doi', '') if work else ''
                if doi and doi in seen_dois:
                    continue
                
                citation = extract_citation_info(work)
                
                # Only add if we have meaningful data
                if citation and citation['authors'] and citation['title'] != 'Untitled':
                    all_citations.append(citation)
                    if doi:
                        seen_dois.add(doi)
        
        # Be polite to the API
        time.sleep(0.5)
    
    print(f"\n✅ Collected {len(all_citations)} unique citations")
    
    # Save to data/citations.json
    output_path = Path(__file__).parent.parent / "data" / "citations.json"
    output_path.parent.mkdir(exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_citations, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Saved to {output_path}")
    
    # Print some stats
    years = [c['year'] for c in all_citations if isinstance(c['year'], int)]
    if years:
        print(f"\n📊 Stats:")
        print(f"  Year range: {min(years)} - {max(years)}")
        print(f"  Avg authors per paper: {sum(len(c['authors']) for c in all_citations) / len(all_citations):.1f}")
        print(f"  Papers with abstracts: {sum(1 for c in all_citations if c['abstract'])}")

if __name__ == "__main__":
    main()
