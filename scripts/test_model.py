#!/usr/bin/env python3
"""
Test the fine-tuned boring academic papers model.
Generate sample papers with various prompts.
"""

import argparse
import torch
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

def load_model(model_path, device="auto"):
    """Load the fine-tuned model."""
    print(f"🤖 Loading model from {model_path}...")
    
    # Determine device
    if device == "auto":
        if torch.cuda.is_available():
            device = "cuda"
        elif torch.backends.mps.is_available():
            device = "mps"
        else:
            device = "cpu"
    
    print(f"   Using device: {device}")
    
    # Check if this is a LoRA checkpoint or merged model
    adapter_config = model_path / "adapter_config.json"
    
    if adapter_config.exists():
        # Load base model + LoRA adapters
        print("   Loading base model + LoRA adapters...")
        base_model = "HuggingFaceTB/SmolLM2-135M"
        
        base = AutoModelForCausalLM.from_pretrained(
            base_model,
            torch_dtype=torch.float32 if device == "mps" else torch.float16,
            device_map="auto" if device == "cuda" else None,
            trust_remote_code=True
        )
        
        model = PeftModel.from_pretrained(base, str(model_path))
        tokenizer = AutoTokenizer.from_pretrained(base_model)
    else:
        # Load merged/full model
        print("   Loading full model...")
        model = AutoModelForCausalLM.from_pretrained(
            str(model_path),
            torch_dtype=torch.float32 if device == "mps" else torch.float16,
            device_map="auto" if device == "cuda" else None,
            trust_remote_code=True
        )
        tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    
    # Move to device if needed
    if device == "mps" and not adapter_config.exists():
        model = model.to(device)
    
    model.eval()
    print("✅ Model loaded!")
    
    return model, tokenizer, device

def generate_paper(model, tokenizer, prompt, device, max_length=1024, temperature=0.8):
    """Generate a paper from a prompt."""
    # Tokenize prompt
    inputs = tokenizer(prompt, return_tensors="pt")
    
    # Move to device
    if device == "cuda":
        inputs = {k: v.to(device) for k, v in inputs.items()}
    elif device == "mps":
        inputs = {k: v.to(device) for k, v in inputs.items()}
    
    # Generate
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_length=max_length,
            temperature=temperature,
            do_sample=True,
            top_p=0.9,
            top_k=50,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id,
        )
    
    # Decode
    generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    return generated_text

# Test prompts for various mundane topics
TEST_PROMPTS = [
    "# An Empirical Investigation of Grocery Shopping Behavior in Suburban Supermarkets\n\n**Abstract**\n\nThis study examines",
    "# The Role of Decision Latency in Footwear Purchase: A Quantitative Analysis\n\n**Abstract**\n\n",
    "# Behavioral Patterns in Waiting in Queues: Evidence from Service Counters\n\n**Abstract**\n\nDespite the prevalence of",
    "# A Mixed-Methods Study of Laundry Sorting in Residential Settings\n\n**Abstract**\n\n",
    "# Parking Space Selection Behavior in Urban Environments\n\n**Abstract**\n\nThis study",
]

def main():
    parser = argparse.ArgumentParser(description="Test boring academic papers model")
    parser.add_argument(
        "--model",
        type=str,
        default="checkpoints/final",
        help="Path to model checkpoint"
    )
    parser.add_argument(
        "--device",
        choices=["auto", "cuda", "mps", "cpu"],
        default="auto",
        help="Device to use"
    )
    parser.add_argument(
        "--prompt",
        type=str,
        help="Custom prompt (or use built-in test prompts)"
    )
    parser.add_argument(
        "--max-length",
        type=int,
        default=1024,
        help="Maximum generation length"
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.8,
        help="Sampling temperature"
    )
    parser.add_argument(
        "--num-samples",
        type=int,
        default=3,
        help="Number of test samples to generate"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Save output to file"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🎓 Boring Academic Papers - Model Testing")
    print("=" * 60)
    
    # Load model
    base_path = Path(__file__).parent.parent
    model_path = base_path / args.model
    
    if not model_path.exists():
        print(f"❌ Error: Model not found at {model_path}")
        print("Train the model first with train.py!")
        return
    
    model, tokenizer, device = load_model(model_path, args.device)
    
    # Generate papers
    results = []
    
    if args.prompt:
        # Use custom prompt
        prompts = [args.prompt]
    else:
        # Use test prompts
        prompts = TEST_PROMPTS[:args.num_samples]
    
    print(f"\n📝 Generating {len(prompts)} sample paper(s)...\n")
    print("=" * 60)
    
    for i, prompt in enumerate(prompts, 1):
        print(f"\n🔬 Sample {i}/{len(prompts)}")
        print(f"Prompt: {prompt[:80]}...")
        print("\nGenerating...")
        
        paper = generate_paper(
            model, tokenizer, prompt, device,
            max_length=args.max_length,
            temperature=args.temperature
        )
        
        results.append({
            'prompt': prompt,
            'generated': paper
        })
        
        print("\n" + "-" * 60)
        print(paper)
        print("-" * 60)
    
    # Save if requested
    if args.output:
        output_path = base_path / args.output
        output_path.parent.mkdir(exist_ok=True, parents=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, result in enumerate(results, 1):
                f.write(f"SAMPLE {i}\n")
                f.write("=" * 60 + "\n")
                f.write(f"PROMPT:\n{result['prompt']}\n\n")
                f.write(f"GENERATED:\n{result['generated']}\n\n")
                f.write("=" * 60 + "\n\n")
        
        print(f"\n💾 Saved to {output_path}")
    
    print("\n" + "=" * 60)
    print("✅ Testing complete!")
    print("=" * 60)
    print(f"\nGenerated {len(results)} sample paper(s)")
    print(f"Model: {model_path}")
    print(f"Device: {device}")
    print(f"Temperature: {args.temperature}")
    print(f"Max length: {args.max_length}")

if __name__ == "__main__":
    main()
