#!/usr/bin/env python3
"""
Procedurally generate boring APA-style academic papers about mundane topics.
Uses template system with randomized components + real citations.
"""

import json
import random
from pathlib import Path
from datetime import datetime

# Mundane topics and their variants
TOPICS = {
    "shopping": {
        "activities": ["purchasing footwear", "selecting groceries", "comparing prices", 
                      "navigating aisles", "waiting in checkout lines", "using shopping carts"],
        "contexts": ["suburban supermarkets", "urban retail environments", "online platforms",
                    "discount stores", "specialty retailers"],
        "measures": ["time spent", "decision latency", "cart organization", "aisle navigation efficiency",
                    "payment processing duration", "product comparison frequency"]
    },
    "cooking": {
        "activities": ["boiling water", "chopping vegetables", "following recipes", 
                      "measuring ingredients", "setting timers", "stirring pasta"],
        "contexts": ["residential kitchens", "weeknight dinner preparation", "meal planning scenarios",
                    "food preparation environments"],
        "measures": ["preparation time", "ingredient measurement accuracy", "stirring frequency",
                    "temperature monitoring behavior", "multitasking efficiency"]
    },
    "commuting": {
        "activities": ["waiting for buses", "walking to destinations", "standing in transit",
                      "planning routes", "checking schedules", "finding parking"],
        "contexts": ["urban environments", "suburban settings", "public transportation systems",
                    "pedestrian pathways", "parking facilities"],
        "measures": ["travel time", "route optimization behavior", "waiting duration",
                    "walking speed", "stress indicators", "schedule adherence"]
    },
    "laundry": {
        "activities": ["sorting clothing", "selecting detergent", "folding garments",
                      "operating washing machines", "timing drying cycles"],
        "contexts": ["residential laundry rooms", "shared facilities", "household settings"],
        "measures": ["sorting accuracy", "cycle selection patterns", "folding efficiency",
                    "detergent measurement behavior", "time allocation"]
    },
    "waiting": {
        "activities": ["standing in queues", "monitoring progress", "checking time",
                      "managing boredom", "observing surroundings"],
        "contexts": ["service counters", "medical offices", "government facilities",
                    "coffee shops", "ticket windows"],
        "measures": ["perceived wait time", "actual wait duration", "patience indicators",
                    "behavioral patterns", "distraction strategies"]
    }
}

# Academic phrases for different sections
INTRO_PHRASES = [
    "remains a ubiquitous yet understudied aspect of daily life",
    "represents a significant but often overlooked dimension of human behavior",
    "constitutes a routine activity with potential implications for",
    "has received limited attention in the empirical literature despite its prevalence",
    "warrants systematic investigation given its frequency in modern life"
]

METHOD_PHRASES = [
    "A convenience sample of",
    "Participants were recruited from",
    "We employed a mixed-methods approach involving",
    "Data collection occurred over a period of",
    "Observational protocols were established to measure"
]

RESULTS_PHRASES = [
    "yielded statistically significant findings",
    "demonstrated modest but reliable effects",
    "showed patterns consistent with",
    "revealed no significant differences between",
    "indicated a trend toward"
]

DISCUSSION_PHRASES = [
    "These findings contribute to our understanding of",
    "The implications for everyday behavior are noteworthy",
    "Future research should examine",
    "Limitations include the specific context of",
    "Practical applications may include"
]

def format_authors_apa(authors):
    """Format author list in APA style."""
    if not authors:
        return "Unknown Author"
    if len(authors) == 1:
        return authors[0]
    elif len(authors) == 2:
        return f"{authors[0]} & {authors[1]}"
    else:
        return f"{authors[0]} et al."

def create_reference(citation):
    """Create APA-style reference from citation."""
    authors_str = format_authors_apa(citation['authors'])
    year = citation['year'] if citation['year'] != 'n.d.' else 'n.d.'
    title = citation['title']
    journal = citation['journal']
    doi = citation['doi']
    
    ref = f"{authors_str} ({year}). {title}. *{journal}*."
    if doi:
        ref += f" https://doi.org/{doi}"
    
    return ref

def generate_paper(citations, paper_num):
    """Generate one complete boring academic paper."""
    
    # Select topic category
    topic_category = random.choice(list(TOPICS.keys()))
    topic_data = TOPICS[topic_category]
    
    # Select specific elements
    activity = random.choice(topic_data["activities"])
    context = random.choice(topic_data["contexts"])
    measure = random.choice(topic_data["measures"])
    
    # Select random citations to use (5-10 citations per paper)
    num_citations = random.randint(5, 10)
    selected_citations = random.sample(citations, min(num_citations, len(citations)))
    
    # Generate title
    title_templates = [
        f"An Empirical Investigation of {activity.title()} in {context.title()}",
        f"{measure.title()} During {activity.title()}: A Quantitative Analysis",
        f"Behavioral Patterns in {activity.title()}: Evidence from {context.title()}",
        f"The Role of {measure.title()} in {activity.title()}",
        f"A Mixed-Methods Study of {activity.title()} in {context.title()}"
    ]
    title = random.choice(title_templates)
    
    # Generate Abstract
    abstract = f"""**Abstract**

This study examines {activity} in {context}. Despite the prevalence of this activity in everyday life, systematic empirical investigation remains limited. We employed observational and survey methodologies to assess {measure} among N = {random.randint(40, 180)} participants. Results indicated that {measure} {random.choice(RESULTS_PHRASES)} (M = {random.uniform(2.1, 15.8):.2f}, SD = {random.uniform(0.8, 3.2):.2f}). {random.choice(DISCUSSION_PHRASES)} {activity}. Implications for understanding routine behavior are discussed.

**Keywords:** {topic_category}, {activity}, {measure}, behavioral observation
"""
    
    # Generate Introduction
    cite1 = selected_citations[0]
    cite2 = selected_citations[1] if len(selected_citations) > 1 else cite1
    
    introduction = f"""**Introduction**

{activity.title()} {random.choice(INTRO_PHRASES)} in contemporary society. While previous research has explored related domains ({format_authors_apa(cite1['authors'])}, {cite1['year']}; {format_authors_apa(cite2['authors'])}, {cite2['year']}), the specific context of {context} remains underexamined. 

The present study addresses this gap by systematically investigating {measure} during {activity}. Understanding these mundane behaviors contributes to a more comprehensive picture of how individuals navigate everyday environments and allocate cognitive resources to routine tasks.
"""
    
    # Generate Methods
    n_participants = random.randint(40, 180)
    age_mean = random.uniform(25, 45)
    age_sd = random.uniform(5, 12)
    
    methods = f"""**Method**

*Participants*

{random.choice(METHOD_PHRASES)} {n_participants} adults (M_age = {age_mean:.1f}, SD = {age_sd:.1f}, {random.randint(45, 65)}% female) {context}. Recruitment occurred through community postings and convenience sampling.

*Measures*

We assessed {measure} using a combination of direct observation and self-report measures. Behavioral coding followed established protocols for naturalistic observation. Inter-rater reliability was acceptable (κ = {random.uniform(0.72, 0.89):.2f}).

*Procedure*

{random.choice(METHOD_PHRASES)} standardized protocols. Observations took place during typical periods of {activity}. Participants provided informed consent, and all procedures were approved by the institutional review board.
"""
    
    # Generate Results
    cite3 = selected_citations[2] if len(selected_citations) > 2 else cite1
    
    results_mean = random.uniform(2.1, 15.8)
    results_sd = random.uniform(0.8, 3.2)
    
    results = f"""**Results**

Analysis of {measure} {random.choice(RESULTS_PHRASES)} (M = {results_mean:.2f}, SD = {results_sd:.2f}, p < .05). Frequency distributions approximated normality (skewness = {random.uniform(-0.5, 0.5):.2f}). 

Secondary analyses revealed that {measure} varied as a function of {random.choice(['time of day', 'day of week', 'environmental conditions', 'prior experience'])} (F({random.randint(1, 3)}, {n_participants - random.randint(2, 5)}) = {random.uniform(3.2, 12.8):.2f}, p < .05), consistent with findings reported by {format_authors_apa(cite3['authors'])} ({cite3['year']}).
"""
    
    # Generate Discussion
    cite4 = selected_citations[3] if len(selected_citations) > 3 else cite1
    cite5 = selected_citations[4] if len(selected_citations) > 4 else cite2
    
    discussion = f"""**Discussion**

{random.choice(DISCUSSION_PHRASES)} {activity} in {context}. Our findings extend previous work ({format_authors_apa(cite4['authors'])}, {cite4['year']}) by documenting specific patterns of {measure} under naturalistic conditions.

{random.choice(DISCUSSION_PHRASES)} optimizing everyday routines and reducing inefficiencies in common activities. As {format_authors_apa(cite5['authors'])} ({cite5['year']}) noted, seemingly minor behavioral patterns can accumulate to meaningful impacts on daily experience.

Limitations include the observational nature of the design and the specific population sampled. Future research should employ experimental manipulations and examine individual differences in approach to {activity}.
"""
    
    # Generate References
    references = "**References**\n\n"
    for citation in selected_citations:
        references += create_reference(citation) + "\n\n"
    
    # Assemble full paper
    full_paper = f"""# {title}

{abstract}

{introduction}

{methods}

{results}

{discussion}

{references}
"""
    
    return full_paper

def main():
    """Generate training dataset."""
    print("📝 Generating boring academic papers...")
    
    # Load citations
    citations_path = Path(__file__).parent.parent / "data" / "citations.json"
    
    if not citations_path.exists():
        print("❌ Error: citations.json not found. Run pull_citations.py first!")
        return
    
    with open(citations_path, 'r', encoding='utf-8') as f:
        citations = json.load(f)
    
    print(f"Loaded {len(citations)} citations")
    
    # Generate papers
    num_papers = 500
    papers = []
    
    for i in range(num_papers):
        if (i + 1) % 50 == 0:
            print(f"  Generated {i + 1}/{num_papers} papers...")
        
        paper = generate_paper(citations, i + 1)
        papers.append({"text": paper})
    
    # Save to JSONL
    output_path = Path(__file__).parent.parent / "data" / "training_data.jsonl"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for paper in papers:
            f.write(json.dumps(paper, ensure_ascii=False) + '\n')
    
    print(f"\n✅ Generated {len(papers)} papers")
    print(f"💾 Saved to {output_path}")
    
    # Stats
    total_chars = sum(len(p['text']) for p in papers)
    avg_length = total_chars / len(papers)
    print(f"\n📊 Stats:")
    print(f"  Total characters: {total_chars:,}")
    print(f"  Average paper length: {avg_length:,.0f} characters")
    print(f"  Estimated tokens: ~{total_chars // 4:,}")

if __name__ == "__main__":
    main()
