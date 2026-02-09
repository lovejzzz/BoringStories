#!/usr/bin/env python3
"""
Prepare and validate the training dataset for SmolLM2 fine-tuning.
Ensures proper format, tokenization compatibility, and splits data if needed.
"""

import json
from pathlib import Path
from collections import Counter

def validate_dataset(data_path):
    """Validate the training dataset format."""
    print(f"🔍 Validating {data_path}...")
    
    papers = []
    line_count = 0
    errors = []
    
    with open(data_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            line_count += 1
            try:
                paper = json.loads(line)
                if 'text' not in paper:
                    errors.append(f"Line {i}: missing 'text' field")
                elif not isinstance(paper['text'], str):
                    errors.append(f"Line {i}: 'text' is not a string")
                elif len(paper['text']) < 100:
                    errors.append(f"Line {i}: text too short ({len(paper['text'])} chars)")
                else:
                    papers.append(paper)
            except json.JSONDecodeError as e:
                errors.append(f"Line {i}: JSON decode error - {e}")
    
    print(f"  Total lines: {line_count}")
    print(f"  Valid papers: {len(papers)}")
    print(f"  Errors: {len(errors)}")
    
    if errors:
        print("\n⚠️  Errors found:")
        for error in errors[:10]:  # Show first 10
            print(f"    {error}")
        if len(errors) > 10:
            print(f"    ... and {len(errors) - 10} more")
    
    return papers

def analyze_dataset(papers):
    """Analyze dataset characteristics."""
    print("\n📊 Dataset Analysis:")
    
    # Length statistics
    lengths = [len(p['text']) for p in papers]
    print(f"  Papers: {len(papers)}")
    print(f"  Min length: {min(lengths):,} chars")
    print(f"  Max length: {max(lengths):,} chars")
    print(f"  Mean length: {sum(lengths) / len(lengths):,.0f} chars")
    print(f"  Median length: {sorted(lengths)[len(lengths) // 2]:,} chars")
    
    # Token estimates (rough: 1 token ≈ 4 chars)
    total_tokens = sum(lengths) // 4
    print(f"  Estimated total tokens: ~{total_tokens:,}")
    print(f"  Estimated avg tokens/paper: ~{total_tokens // len(papers):,}")
    
    # Content analysis
    total_text = ' '.join(p['text'] for p in papers)
    
    # Check for key academic terms
    academic_terms = ['Abstract', 'Introduction', 'Method', 'Results', 'Discussion', 'References']
    for term in academic_terms:
        count = sum(1 for p in papers if term in p['text'])
        print(f"  Papers with '{term}': {count} ({count/len(papers)*100:.1f}%)")
    
    return {
        'num_papers': len(papers),
        'total_chars': sum(lengths),
        'total_tokens': total_tokens,
        'avg_chars': sum(lengths) / len(papers),
        'avg_tokens': total_tokens // len(papers)
    }

def split_dataset(papers, train_ratio=0.9):
    """Split into train/val sets."""
    import random
    random.seed(42)
    
    shuffled = papers.copy()
    random.shuffle(shuffled)
    
    split_idx = int(len(shuffled) * train_ratio)
    train_set = shuffled[:split_idx]
    val_set = shuffled[split_idx:]
    
    return train_set, val_set

def save_split_datasets(train_set, val_set, base_path):
    """Save train and validation sets."""
    train_path = base_path.parent / "training_data_train.jsonl"
    val_path = base_path.parent / "training_data_val.jsonl"
    
    with open(train_path, 'w', encoding='utf-8') as f:
        for paper in train_set:
            f.write(json.dumps(paper, ensure_ascii=False) + '\n')
    
    with open(val_path, 'w', encoding='utf-8') as f:
        for paper in val_set:
            f.write(json.dumps(paper, ensure_ascii=False) + '\n')
    
    print(f"\n💾 Saved splits:")
    print(f"  Train: {train_path} ({len(train_set)} papers)")
    print(f"  Val: {val_path} ({len(val_set)} papers)")
    
    return train_path, val_path

def main():
    """Prepare dataset for training."""
    data_path = Path(__file__).parent.parent / "data" / "training_data.jsonl"
    
    if not data_path.exists():
        print(f"❌ Error: {data_path} not found. Run generate_training_data.py first!")
        return
    
    # Validate
    papers = validate_dataset(data_path)
    
    if not papers:
        print("❌ No valid papers found!")
        return
    
    # Analyze
    stats = analyze_dataset(papers)
    
    # Split into train/val
    print("\n✂️  Splitting dataset (90% train, 10% val)...")
    train_set, val_set = split_dataset(papers, train_ratio=0.9)
    
    # Save splits
    train_path, val_path = save_split_datasets(train_set, val_set, data_path)
    
    print("\n✅ Dataset preparation complete!")
    print(f"\nReady for training:")
    print(f"  Training samples: {len(train_set)}")
    print(f"  Validation samples: {len(val_set)}")
    print(f"  Estimated training tokens: ~{stats['total_tokens'] * 0.9:,.0f}")

if __name__ == "__main__":
    main()
