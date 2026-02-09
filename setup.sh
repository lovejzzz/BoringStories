#!/bin/bash
# Quick setup script for Boring Academic Papers project

set -e  # Exit on error

echo "======================================"
echo "🎓 Boring Academic Papers - Setup"
echo "======================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if data already exists
if [ -f "data/citations.json" ] && [ -f "data/training_data.jsonl" ]; then
    echo "⚠️  Data files already exist. Skipping data generation."
    echo ""
    read -p "Do you want to regenerate data? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Regenerating data..."
    else
        echo "Using existing data. Skipping to training setup."
        echo ""
        echo "To train the model, run:"
        echo "  python3 scripts/train.py"
        exit 0
    fi
fi

# Step 1: Install dependencies
echo "📦 Step 1: Installing dependencies..."
echo "This may take a few minutes..."
echo ""
pip3 install -r requirements.txt
echo ""
echo "✅ Dependencies installed"
echo ""

# Step 2: Pull citations
echo "📚 Step 2: Pulling citations from OpenAlex..."
echo "This will take 2-3 minutes..."
echo ""
python3 scripts/pull_citations.py
echo ""

# Step 3: Generate training data
echo "📝 Step 3: Generating training papers..."
echo "This will take ~30 seconds..."
echo ""
python3 scripts/generate_training_data.py
echo ""

# Step 4: Prepare dataset
echo "✂️  Step 4: Preparing dataset..."
echo ""
python3 scripts/prepare_dataset.py
echo ""

# Done
echo "======================================"
echo "✅ Setup Complete!"
echo "======================================"
echo ""
echo "Your boring academic papers dataset is ready!"
echo ""
echo "📊 What we created:"
echo "  - 1,983 real citations from OpenAlex"
echo "  - 500 generated papers (~584k tokens)"
echo "  - Train/validation split ready"
echo ""
echo "🚀 Next steps:"
echo ""
echo "To train the model (30-90 minutes):"
echo "  python3 scripts/train.py"
echo ""
echo "To test after training:"
echo "  python3 scripts/test_model.py"
echo ""
echo "To export for mobile:"
echo "  python3 scripts/export_gguf.py"
echo ""
echo "See README.md for full documentation."
echo ""
