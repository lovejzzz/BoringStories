#!/usr/bin/env python3
"""
Export fine-tuned model to GGUF format for llama.cpp / mobile deployment.
"""

import argparse
import shutil
import subprocess
from pathlib import Path
import sys

def check_llama_cpp():
    """Check if llama.cpp convert script is available."""
    # Common locations for llama.cpp
    possible_paths = [
        Path.home() / "llama.cpp" / "convert-hf-to-gguf.py",
        Path.home() / "projects" / "llama.cpp" / "convert-hf-to-gguf.py",
        Path("/opt/llama.cpp/convert-hf-to-gguf.py"),
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    
    # Check if it's in PATH
    if shutil.which("convert-hf-to-gguf.py"):
        return "convert-hf-to-gguf.py"
    
    return None

def merge_lora_weights(base_model, lora_model, output_path):
    """Merge LoRA weights back into base model for export."""
    print("🔀 Merging LoRA weights into base model...")
    
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel
    
    # Load base model
    print(f"  Loading base model: {base_model}")
    base = AutoModelForCausalLM.from_pretrained(
        base_model,
        torch_dtype="auto",
        device_map="cpu",  # Use CPU for merging
        trust_remote_code=True
    )
    
    # Load LoRA model
    print(f"  Loading LoRA adapters: {lora_model}")
    model = PeftModel.from_pretrained(base, lora_model)
    
    # Merge
    print("  Merging...")
    model = model.merge_and_unload()
    
    # Save merged model
    print(f"  Saving merged model to: {output_path}")
    output_path.mkdir(exist_ok=True, parents=True)
    model.save_pretrained(str(output_path))
    
    # Save tokenizer
    tokenizer = AutoTokenizer.from_pretrained(base_model)
    tokenizer.save_pretrained(str(output_path))
    
    print("✅ Merge complete!")
    return output_path

def convert_to_gguf(model_path, output_path, quantization="q8_0"):
    """Convert merged model to GGUF format."""
    print(f"\n📦 Converting to GGUF format (quantization: {quantization})...")
    
    convert_script = check_llama_cpp()
    
    if not convert_script:
        print("\n⚠️  llama.cpp convert script not found!")
        print("\nTo convert to GGUF, you need llama.cpp:")
        print("  1. Clone llama.cpp:")
        print("     git clone https://github.com/ggerganov/llama.cpp")
        print("     cd llama.cpp && pip install -r requirements.txt")
        print("\n  2. Then run this script again, or manually convert:")
        print(f"     python llama.cpp/convert-hf-to-gguf.py {model_path} \\")
        print(f"       --outfile {output_path} --outtype {quantization}")
        return False
    
    # Run conversion
    output_file = output_path.parent / f"{output_path.stem}-{quantization}.gguf"
    
    cmd = [
        sys.executable,
        str(convert_script),
        str(model_path),
        "--outfile", str(output_file),
        "--outtype", quantization
    ]
    
    print(f"  Running: {' '.join(str(c) for c in cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        print(f"\n✅ GGUF export complete: {output_file}")
        print(f"   File size: {output_file.stat().st_size / 1024 / 1024:.1f} MB")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during conversion:")
        print(e.stderr)
        return False

def main():
    parser = argparse.ArgumentParser(description="Export fine-tuned model to GGUF")
    parser.add_argument(
        "--model",
        type=str,
        default="checkpoints/final",
        help="Path to fine-tuned model checkpoint"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="exports/merged-model",
        help="Output path for merged model"
    )
    parser.add_argument(
        "--quantization",
        type=str,
        default="q8_0",
        choices=["f32", "f16", "q8_0", "q4_0", "q4_1"],
        help="GGUF quantization type"
    )
    parser.add_argument(
        "--skip-merge",
        action="store_true",
        help="Skip merging (if already merged)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("📦 GGUF Export for Boring Academic Papers")
    print("=" * 60)
    
    base_path = Path(__file__).parent.parent
    model_path = base_path / args.model
    output_path = base_path / args.output
    
    # Check model exists
    if not model_path.exists():
        print(f"❌ Error: Model not found at {model_path}")
        print("Train the model first with train.py!")
        return
    
    # Step 1: Merge LoRA weights (if needed)
    if not args.skip_merge:
        # Detect if this is a LoRA model by checking for adapter_config.json
        adapter_config = model_path / "adapter_config.json"
        
        if adapter_config.exists():
            # This is a LoRA model, need to merge
            base_model = "HuggingFaceTB/SmolLM2-135M"
            merged_path = merge_lora_weights(base_model, str(model_path), output_path)
        else:
            # Already merged or full model
            print("✅ Model appears to be already merged")
            merged_path = model_path
    else:
        print("⏭️  Skipping merge step")
        merged_path = output_path if output_path.exists() else model_path
    
    # Step 2: Convert to GGUF
    gguf_output = base_path / "exports" / "boring-papers"
    success = convert_to_gguf(merged_path, gguf_output, args.quantization)
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Export complete!")
        print("=" * 60)
        print(f"\nYour GGUF model is ready for deployment.")
        print(f"Use with llama.cpp, Ollama, or mobile apps.")
    else:
        print("\n⚠️  GGUF conversion requires llama.cpp")
        print(f"   Merged model saved to: {output_path}")
        print(f"   You can use this with HuggingFace transformers")

if __name__ == "__main__":
    main()
