#!/usr/bin/env python3
"""
Fine-tune SmolLM2-360M-Instruct on boring stories using LoRA.
Supports CUDA and MPS (Mac).
"""

import argparse
import json
import torch
from pathlib import Path
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, TaskType, PeftModel, prepare_model_for_kbit_training
import os

# Hyperparameters - Updated for v2 (boring stories, larger model)
MODEL_NAME = "HuggingFaceTB/SmolLM2-360M-Instruct"
LORA_R = 32
LORA_ALPHA = 64
LORA_DROPOUT = 0.05
EPOCHS = 10
BATCH_SIZE = 1
GRAD_ACCUM_STEPS = 16
LEARNING_RATE = 2e-4
MAX_SEQ_LENGTH = 2048
WARMUP_STEPS = 100

def get_device():
    """Detect and return the best available device."""
    if torch.cuda.is_available():
        device = "cuda"
        print(f"🚀 Using CUDA: {torch.cuda.get_device_name(0)}")
    elif torch.backends.mps.is_available():
        device = "mps"
        print(f"🚀 Using MPS (Apple Silicon)")
    else:
        device = "cpu"
        print(f"⚠️  Using CPU (this will be slow!)")
    
    return device

def load_training_data(data_path):
    """Load training data from JSONL."""
    print(f"📂 Loading training data from {data_path}...")
    
    # Check if we have train/val splits (v2 format)
    train_path = data_path.parent / "training_data_v2_train.jsonl"
    val_path = data_path.parent / "training_data_v2_val.jsonl"
    
    if train_path.exists() and val_path.exists():
        print("  Found v2 train/val splits")
        dataset = load_dataset('json', data_files={
            'train': str(train_path),
            'validation': str(val_path)
        })
    else:
        # Fallback to old format or full file
        old_train = data_path.parent / "training_data_train.jsonl"
        old_val = data_path.parent / "training_data_val.jsonl"
        
        if old_train.exists() and old_val.exists():
            print("  Found v1 train/val splits")
            dataset = load_dataset('json', data_files={
                'train': str(old_train),
                'validation': str(old_val)
            })
        else:
            print("  Loading full dataset and splitting")
            dataset = load_dataset('json', data_files=str(data_path))
            # Split 90/10
            dataset = dataset['train'].train_test_split(test_size=0.1, seed=42)
            dataset['validation'] = dataset.pop('test')
    
    print(f"  Train samples: {len(dataset['train'])}")
    print(f"  Val samples: {len(dataset['validation'])}")
    
    return dataset

def prepare_model_and_tokenizer(device):
    """Load model and tokenizer, apply LoRA."""
    print(f"\n🤖 Loading model: {MODEL_NAME}")
    
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    
    # Set pad token if not present
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    # Load model
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float32 if device == "mps" else torch.float16,
        device_map="auto" if device == "cuda" else None,
        trust_remote_code=True
    )
    
    # Enable gradient checkpointing to save VRAM
    print("  Enabling gradient checkpointing...")
    model.gradient_checkpointing_enable()
    
    # Move to device if not using device_map
    if device == "mps":
        model = model.to(device)
    
    print(f"  Model parameters: {model.num_parameters():,}")
    
    # Configure LoRA
    print(f"\n🔧 Applying LoRA (r={LORA_R}, alpha={LORA_ALPHA})...")
    
    lora_config = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        lora_dropout=LORA_DROPOUT,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],  # Attention layers
    )
    
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    
    return model, tokenizer

def tokenize_function(examples, tokenizer):
    """Tokenize the text data."""
    result = tokenizer(
        examples["text"],
        truncation=True,
        max_length=MAX_SEQ_LENGTH,
        padding="max_length",
    )
    
    # For causal LM, labels are the same as input_ids
    # Replace padding token ids with -100 so they're ignored in loss
    labels = []
    for ids in result["input_ids"]:
        labels.append([id if id != tokenizer.pad_token_id else -100 for id in ids])
    result["labels"] = labels
    
    return result

def train_model(model, tokenizer, dataset, output_dir, device):
    """Train the model."""
    print(f"\n🏋️ Starting training...")
    print(f"  Epochs: {EPOCHS}")
    print(f"  Batch size: {BATCH_SIZE}")
    print(f"  Gradient accumulation: {GRAD_ACCUM_STEPS}")
    print(f"  Effective batch size: {BATCH_SIZE * GRAD_ACCUM_STEPS}")
    print(f"  Learning rate: {LEARNING_RATE}")
    
    # Tokenize dataset
    print("\n📝 Tokenizing dataset...")
    tokenized_dataset = dataset.map(
        lambda x: tokenize_function(x, tokenizer),
        batched=True,
        remove_columns=dataset["train"].column_names,
        desc="Tokenizing"
    )
    
    # Use default data collator since we handle labels in tokenization
    from transformers import default_data_collator
    data_collator = default_data_collator
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=str(output_dir),
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        gradient_accumulation_steps=GRAD_ACCUM_STEPS,
        learning_rate=LEARNING_RATE,
        warmup_steps=WARMUP_STEPS,
        logging_steps=10,
        eval_strategy="steps",
        eval_steps=50,
        save_strategy="steps",
        save_steps=50,
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        fp16=device == "cuda",  # Only use fp16 on CUDA
        push_to_hub=False,
        report_to="none",  # Disable wandb etc
        dataloader_pin_memory=device == "cuda",
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset["train"],
        eval_dataset=tokenized_dataset["validation"],
        data_collator=data_collator,
    )
    
    # Train
    print("\n🚀 Training started...\n")
    trainer.train()
    
    print("\n✅ Training complete!")
    
    # Save final model
    final_path = output_dir / "final"
    print(f"💾 Saving final model to {final_path}")
    trainer.save_model(str(final_path))
    tokenizer.save_pretrained(str(final_path))
    
    return trainer

def main():
    parser = argparse.ArgumentParser(description="Fine-tune SmolLM2 on boring stories")
    parser.add_argument(
        "--device",
        choices=["auto", "cuda", "mps", "cpu"],
        default="auto",
        help="Device to use for training"
    )
    parser.add_argument(
        "--data",
        type=str,
        default="data/training_data_v2.jsonl",
        help="Path to training data"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="checkpoints",
        help="Output directory for checkpoints"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("📖 Boring Stories - Model Training (v2)")
    print("=" * 60)
    
    # Determine device
    if args.device == "auto":
        device = get_device()
    else:
        device = args.device
        print(f"🔧 Using specified device: {device}")
    
    # Paths
    base_path = Path(__file__).parent.parent
    data_path = base_path / args.data
    output_dir = base_path / args.output
    output_dir.mkdir(exist_ok=True, parents=True)
    
    # Check data exists
    if not data_path.exists():
        print(f"❌ Error: Training data not found at {data_path}")
        print("Run generate_training_data.py first!")
        return
    
    # Load data
    dataset = load_training_data(data_path)
    
    # Prepare model
    model, tokenizer = prepare_model_and_tokenizer(device)
    
    # Train
    trainer = train_model(model, tokenizer, dataset, output_dir, device)
    
    # Print final stats
    print("\n" + "=" * 60)
    print("📊 Training Summary")
    print("=" * 60)
    print(f"Model: {MODEL_NAME}")
    print(f"LoRA r={LORA_R}, alpha={LORA_ALPHA}")
    print(f"Epochs: {EPOCHS}")
    print(f"Batch size: {BATCH_SIZE} (effective: {BATCH_SIZE * GRAD_ACCUM_STEPS})")
    print(f"Gradient checkpointing: enabled")
    print(f"Final model saved to: {output_dir / 'final'}")
    print("\n🎉 All done! Run test_model.py to generate boring stories.")

if __name__ == "__main__":
    main()
