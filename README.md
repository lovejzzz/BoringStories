# 🎓 Boring Academic Papers

A fine-tuned **SmolLM2-135M** model that generates APA-style academic papers about completely mundane topics — grocery shopping, waiting in line, doing laundry, buying shoes — but with **real academic citations** from OpenAlex.

Think: *"An Empirical Investigation of Queue Waiting Behavior in Coffee Shops: A Mixed-Methods Analysis"* or *"The Role of Decision Latency in Footwear Purchase Decisions."*

Academic rigor applied to the most boring aspects of daily life. Perfect for:
- Making fun of academic verbosity
- Generating plausible-sounding but absurd papers
- Training data for detecting academic BS
- Entertainment

## 🏗️ Project Structure

```
boring-papers/
├── scripts/
│   ├── pull_citations.py        # Fetch real citations from OpenAlex
│   ├── generate_training_data.py # Generate synthetic boring papers
│   ├── prepare_dataset.py       # Validate and split dataset
│   ├── train.py                 # Fine-tune SmolLM2 with LoRA
│   ├── test_model.py            # Test inference
│   └── export_gguf.py           # Export to GGUF for mobile
├── data/
│   ├── citations.json           # Real citations from OpenAlex
│   ├── training_data.jsonl      # Generated training papers
│   ├── training_data_train.jsonl
│   └── training_data_val.jsonl
├── checkpoints/                 # Training checkpoints
└── exports/                     # Exported models (GGUF, etc.)
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd ~/Projects/boring-papers
pip install -r requirements.txt
```

**Requirements:**
- Python 3.8+
- PyTorch 2.0+
- 4GB+ RAM (8GB+ recommended)
- GPU optional but recommended (CUDA or Apple Silicon MPS)

### 2. Pull Real Citations

Fetch ~2000 real academic papers from OpenAlex (free, no API key needed):

```bash
python scripts/pull_citations.py
```

This searches OpenAlex for papers on mundane topics: consumer behavior, food preparation, transportation, etc. Citations are saved to `data/citations.json`.

**Time:** ~2-3 minutes

### 3. Generate Training Data

Create 500 procedurally-generated boring academic papers:

```bash
python scripts/generate_training_data.py
```

Each paper includes:
- Title, Abstract, Introduction, Methods, Results, Discussion, References
- Real citations injected from `citations.json`
- Academic tone applied to mundane topics
- Proper APA formatting

**Output:** `data/training_data.jsonl` (~500 papers, ~2-3 million tokens)

### 4. Prepare Dataset (Optional)

Validate and split into train/val sets:

```bash
python scripts/prepare_dataset.py
```

This creates `training_data_train.jsonl` (90%) and `training_data_val.jsonl` (10%).

### 5. Train the Model

Fine-tune SmolLM2-135M using LoRA:

```bash
# Auto-detect device (CUDA, MPS, or CPU)
python scripts/train.py

# Or specify device
python scripts/train.py --device cuda
python scripts/train.py --device mps  # Mac M1/M2/M3
```

**Training Configuration:**
- Model: `HuggingFaceTB/SmolLM2-135M` (135M parameters)
- LoRA: rank=16, alpha=32 (only ~1M trainable params)
- Epochs: 3
- Batch size: 4 (effective 16 with grad accumulation)
- Learning rate: 2e-4
- Hardware: Works on GPU or CPU (GPU strongly recommended)

**Time:** 
- GPU (RTX 3090): ~30-45 minutes
- Mac M1/M2 (MPS): ~1-2 hours  
- CPU: ~4-8 hours (not recommended)

**Output:** `checkpoints/final/` contains the fine-tuned model

### 6. Test the Model

Generate sample boring papers:

```bash
# Generate 3 test papers
python scripts/test_model.py

# Custom prompt
python scripts/test_model.py --prompt "# A Study of Parking Behavior\n\n**Abstract**\n\n"

# Save output
python scripts/test_model.py --output results/samples.txt

# Adjust creativity
python scripts/test_model.py --temperature 0.9 --max-length 2048
```

### 7. Export for Mobile (Optional)

Convert to GGUF format for llama.cpp / mobile deployment:

```bash
python scripts/export_gguf.py --quantization q8_0
```

**Note:** Requires [llama.cpp](https://github.com/ggerganov/llama.cpp) to be cloned locally.

## 📊 Model Details

- **Base Model:** SmolLM2-135M (HuggingFace)
- **Fine-tuning:** LoRA (Low-Rank Adaptation)
  - Rank: 16
  - Alpha: 32
  - Target modules: Attention layers (q_proj, k_proj, v_proj, o_proj)
  - Trainable params: ~1M out of 135M
- **Training Data:** 500 procedurally-generated papers with real citations
- **Context Length:** 2048 tokens
- **Training Time:** ~30-90 minutes (depending on hardware)

## 🎯 Example Outputs

**Prompt:**
```
# An Empirical Investigation of Grocery Shopping Behavior in Suburban Supermarkets

**Abstract**

This study examines
```

**Generated:**
```
...grocery cart navigation patterns among adult consumers. Despite 
the ubiquitous nature of this activity, systematic research remains 
limited. We employed observational protocols to measure aisle 
traversal efficiency (M = 4.3 minutes, SD = 1.2) and product 
comparison frequency. Results indicated that decision latency 
varied as a function of product category (F(2, 147) = 8.4, p < .05). 
These findings contribute to our understanding of routine consumer 
behavior in retail environments...
```

## 🛠️ Development

### Project Goals

- ✅ Generate plausible-sounding academic papers
- ✅ Use real citations (not made up)
- ✅ Apply academic tone to mundane topics
- ✅ Support mobile deployment (GGUF export)
- ✅ Keep model small (<200MB) for accessibility

### Dataset Generation Strategy

Rather than using expensive LLM APIs, we use **procedural generation**:
- Template system with randomized components
- Topic categories (shopping, cooking, commuting, etc.)
- Academic phrase banks for each section
- Real citations injected from OpenAlex
- Statistical results with realistic means/SDs
- Proper APA formatting

This generates diverse, realistic training data at near-zero cost.

### Fine-tuning Approach

**Why LoRA?**
- Trains only ~1M parameters instead of 135M
- 10x faster training, less memory
- Easy to merge back to full model
- Preserves base model's general capabilities

**Why SmolLM2-135M?**
- Small enough to run on consumer hardware
- Fast inference (even on CPU)
- Good instruction-following
- Can be quantized for mobile

## 📝 Citation Data

Real citations pulled from **OpenAlex** (free, open API):
- ~2000 papers across relevant domains
- Topics: consumer behavior, food science, transportation, psychology, etc.
- Includes: authors, year, title, journal, DOI, abstract
- All open-access, English-language papers

## 🤔 FAQ

**Q: Can I use a different base model?**  
A: Yes! Edit `MODEL_NAME` in `train.py`. Works with any HuggingFace causal LM.

**Q: How do I make it more/less creative?**  
A: Adjust `--temperature` in `test_model.py` (0.7 = conservative, 1.0 = creative)

**Q: Can I add more topics?**  
A: Yes! Edit the `TOPICS` dictionary in `generate_training_data.py`

**Q: How much does this cost?**  
A: $0! OpenAlex is free, data generation is procedural, training is local.

**Q: Is the model suitable for production?**  
A: This is a novelty/research project. Don't use for actual academic work! 😄

**Q: Can I train on actual academic papers?**  
A: You could, but most journals' terms prohibit redistribution. Procedural generation avoids this.

## 📜 License

MIT License - Do whatever you want with this!

The model inherits SmolLM2's license (Apache 2.0).  
Citations from OpenAlex are CC0 (public domain).

## 🙏 Acknowledgments

- **SmolLM2** by HuggingFace (base model)
- **OpenAlex** (free citation database)
- **PEFT** by HuggingFace (LoRA implementation)
- Every academic who's written a boring paper (inspiration ✨)

## 🐛 Troubleshooting

**"CUDA out of memory"**
- Reduce `BATCH_SIZE` in `train.py` (try 2 or 1)
- Reduce `MAX_SEQ_LENGTH` (try 1024)

**"MPS backend not available"**
- Update PyTorch: `pip install --upgrade torch`
- Use `--device cpu` instead

**"Model generates gibberish"**
- Train for more epochs
- Check that training loss is decreasing
- Try lower temperature in generation

**"Citations not found"**
- Run `pull_citations.py` first
- Check `data/citations.json` exists

## 🎉 Have Fun!

This is a silly project, but it's also a complete end-to-end ML pipeline:
- Data collection
- Synthetic data generation  
- Fine-tuning with LoRA
- Inference
- Model export

Feel free to adapt it for serious projects!

---

*"The present study warrants systematic investigation given its frequency in modern life."* 🎓
