#!/usr/bin/env python3
"""
Generate all 3 sample papers for the Boring Papers demo.
"""
import sys
from pathlib import Path

# Import the generator
from generate_paper import PaperGenerator


def main():
    """Generate all three sample papers."""
    
    # Paths
    project_dir = Path.home() / "Projects" / "boring-papers"
    model_path = project_dir / "checkpoints" / "merged"
    citations_path = project_dir / "data" / "citations.json"
    samples_dir = project_dir / "samples"
    
    # Create samples directory
    samples_dir.mkdir(parents=True, exist_ok=True)
    
    # Topics to generate
    topics = [
        ("A man goes to a shopping mall to buy shoes and comes home", "paper_1.txt"),
        ("Waiting in line at the post office", "paper_2.txt"),
        ("Microwaving leftover pasta for dinner", "paper_3.txt"),
    ]
    
    # Create generator
    print("\n" + "="*80)
    print("BORING PAPERS DEMO - Generating 3 Sample Papers")
    print("="*80 + "\n")
    
    generator = PaperGenerator(str(model_path), str(citations_path))
    
    # Generate each paper
    for i, (topic, filename) in enumerate(topics, 1):
        print(f"\n{'='*80}")
        print(f"PAPER {i}/3: {topic}")
        print(f"{'='*80}\n")
        
        # Generate
        paper = generator.create_full_paper(topic, n_citations=8)
        
        # Save
        output_path = samples_dir / filename
        output_path.write_text(paper)
        
        print(f"\n✅ Saved to: {output_path}")
        print(f"\n{'─'*80}")
        print("FULL TEXT:")
        print(f"{'─'*80}\n")
        print(paper)
        print(f"\n{'='*80}\n")
    
    print(f"\n🎉 ALL DONE! Generated 3 papers in {samples_dir}")
    print(f"\nFiles created:")
    for _, filename in topics:
        path = samples_dir / filename
        size_kb = path.stat().st_size / 1024
        print(f"  - {filename} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
