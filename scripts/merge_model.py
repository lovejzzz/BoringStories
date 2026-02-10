#!/usr/bin/env python3
"""
Merge LoRA adapter into SmolLM2-135M base model.
"""
import os
import sys
from pathlib import Path

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel
except ImportError:
    print("ERROR: Required packages not installed.")
    print("Please run: python3 -m pip install transformers peft torch accelerate safetensors")
    sys.exit(1)

def merge_lora_model():
    """Merge LoRA adapter with base model and save."""
    
    # Paths
    project_dir = Path.home() / "Projects" / "boring-papers"
    adapter_path = project_dir / "checkpoints" / "final"
    output_path = project_dir / "checkpoints" / "merged"
    
    print(f"🔧 Loading base model: HuggingFaceTB/SmolLM2-135M-Instruct")
    
    # Load base model
    base_model = AutoModelForCausalLM.from_pretrained(
        "HuggingFaceTB/SmolLM2-135M-Instruct",
        torch_dtype=torch.float32,  # Use float32 for CPU/MPS
        device_map={"": "cpu"},  # Start on CPU, we'll move to MPS if available
        trust_remote_code=True
    )
    
    print(f"✅ Base model loaded")
    print(f"🔧 Loading LoRA adapter from: {adapter_path}")
    
    # Load PEFT model
    model = PeftModel.from_pretrained(
        base_model,
        str(adapter_path),
        torch_dtype=torch.float32
    )
    
    print(f"✅ LoRA adapter loaded")
    print(f"🔧 Merging LoRA weights into base model...")
    
    # Merge and unload
    merged_model = model.merge_and_unload()
    
    print(f"✅ Model merged successfully")
    print(f"💾 Saving merged model to: {output_path}")
    
    # Create output directory
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Save merged model
    merged_model.save_pretrained(str(output_path))
    
    # Also save tokenizer
    print(f"💾 Saving tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained("HuggingFaceTB/SmolLM2-135M-Instruct")
    tokenizer.save_pretrained(str(output_path))
    
    print(f"\n✅ DONE! Merged model saved to: {output_path}")
    
    # Print file sizes
    print(f"\n📊 Output files:")
    for file in output_path.iterdir():
        if file.is_file():
            size_mb = file.stat().st_size / (1024 * 1024)
            print(f"  {file.name}: {size_mb:.2f} MB")
    
    return output_path

if __name__ == "__main__":
    merge_lora_model()
