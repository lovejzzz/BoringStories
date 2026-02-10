#!/usr/bin/env python3
"""
Generate boring academic papers from mundane topics using the fine-tuned SmolLM2 model.
"""
import sys
from pathlib import Path

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
except ImportError:
    print("ERROR: Required packages not installed.")
    print("Please run: python3 -m pip install transformers torch")
    sys.exit(1)

from citation_matcher import CitationMatcher


class PaperGenerator:
    """Generate academic papers from mundane topics."""
    
    def __init__(self, model_path: str, citations_path: str):
        """Load model and citation matcher."""
        print(f"🔧 Loading model from: {model_path}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            torch_dtype=torch.float32,
            device_map={"": "cpu"},
            low_cpu_mem_usage=True
        )
        
        print(f"✅ Model loaded")
        
        # Load citation matcher
        self.citation_matcher = CitationMatcher(citations_path)
        
        # Check if model has pad token
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
            self.model.config.pad_token_id = self.model.config.eos_token_id
    
    def generate_paper(self, topic: str, max_length: int = 800, temperature: float = 0.8) -> str:
        """Generate an academic paper about a mundane topic."""
        
        # Create prompt in the training format
        prompt = f"""Title: A Phenomenological Analysis of {topic}

Abstract: This study investigates"""
        
        print(f"\n📝 Generating paper about: '{topic}'")
        print(f"🎲 Using temperature: {temperature}, max_length: {max_length}")
        
        # Tokenize
        inputs = self.tokenizer(prompt, return_tensors="pt", padding=True)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                inputs["input_ids"],
                max_length=max_length,
                temperature=temperature,
                do_sample=True,
                top_p=0.92,
                top_k=50,
                repetition_penalty=1.15,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                no_repeat_ngram_size=3,
            )
        
        # Decode
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        print(f"✅ Generated {len(generated_text)} characters")
        
        return generated_text
    
    def create_full_paper(self, topic: str, n_citations: int = 8) -> str:
        """Generate paper and inject citations."""
        # Generate base paper
        paper_text = self.generate_paper(topic)
        
        # Add citations
        print(f"🔧 Injecting citations...")
        paper_with_citations = self.citation_matcher.add_citations_to_paper(
            paper_text, 
            n_citations=n_citations
        )
        
        # Format nicely
        formatted_paper = self._format_paper(paper_with_citations)
        
        return formatted_paper
    
    def _format_paper(self, text: str) -> str:
        """Add some formatting for readability."""
        # Ensure proper spacing around sections
        text = text.replace("Abstract:", "\nAbstract:\n")
        text = text.replace("Introduction:", "\n\nIntroduction:\n")
        text = text.replace("Methods:", "\n\nMethods:\n")
        text = text.replace("Results:", "\n\nResults:\n")
        text = text.replace("Discussion:", "\n\nDiscussion:\n")
        text = text.replace("Conclusion:", "\n\nConclusion:\n")
        text = text.replace("References", "\n\nReferences\n")
        
        # Clean up multiple newlines
        while "\n\n\n" in text:
            text = text.replace("\n\n\n", "\n\n")
        
        return text


def main():
    """Main demo pipeline."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate boring academic papers")
    parser.add_argument("--topic", type=str, required=True, help="Mundane topic to write about")
    parser.add_argument("--output", type=str, help="Output file path")
    parser.add_argument("--citations", type=int, default=8, help="Number of citations to inject")
    parser.add_argument("--max-length", type=int, default=800, help="Max generation length")
    parser.add_argument("--temperature", type=float, default=0.8, help="Generation temperature")
    
    args = parser.parse_args()
    
    # Paths
    project_dir = Path.home() / "Projects" / "boring-papers"
    model_path = project_dir / "checkpoints" / "merged"
    citations_path = project_dir / "data" / "citations.json"
    
    # Create generator
    generator = PaperGenerator(str(model_path), str(citations_path))
    
    # Generate paper
    print(f"\n{'='*80}")
    print(f"GENERATING PAPER")
    print(f"{'='*80}")
    
    paper = generator.create_full_paper(
        args.topic,
        n_citations=args.citations
    )
    
    # Save or print
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(paper)
        print(f"\n💾 Saved to: {output_path}")
    else:
        print(f"\n{'='*80}")
        print(f"GENERATED PAPER")
        print(f"{'='*80}\n")
        print(paper)


if __name__ == "__main__":
    main()
