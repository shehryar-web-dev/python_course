"""
Phase 9 — Lesson 5: Transfer Learning & Hugging Face

Transfer Learning: start from a pretrained model instead of random weights.
  - Training from scratch: needs millions of images + weeks on GPUs
  - Transfer learning: fine-tune in hours on thousands of examples

Hugging Face: library with 50,000+ pretrained models and one-line API.
  pip install transformers

Two approaches:
  1. pipeline() — one-liner for common tasks (no ML knowledge needed)
  2. from_pretrained() — load model + tokenizer, customize, fine-tune

Install: uv add transformers torch torchvision
         (transformers may download models on first run ~100MB-1GB)

Run: python 05_transfer_learning_and_huggingface.py
"""
import torch
import torch.nn as nn

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(42)
print(f"Device: {device}")

# ── 1. Transfer Learning Concepts ────────────────────────────
print("\n" + "=" * 60)
print("1. TRANSFER LEARNING CONCEPTS")
print("=" * 60)

tl_explanation = """
What gets transferred?
  A model trained on ImageNet (1M+ images, 1000 classes) has learned:
  - Layer 1-2: edges, colors, gradients (universal)
  - Layer 3-5: textures, shapes (broadly useful)
  - Layer 6+:  dog ears, car wheels, face features (task-specific)

  The early layers are GENERIC — they work for your task too.
  You keep those and fine-tune or replace only the final layers.

Three strategies (increasing compute required):

1. Feature extraction (frozen backbone):
   - Freeze all pretrained weights
   - Train only the new head (last layer you replaced)
   - Fast, needs minimal data (~100s of samples per class)
   - Use when: similar domain, small dataset

2. Fine-tuning (unfreeze later layers):
   - Freeze first N layers, train the rest
   - Or unfreeze all but use very small lr for pretrained layers
   - Moderate compute, needs more data (~1K+ samples per class)
   - Use when: slightly different domain, medium dataset

3. Full fine-tuning:
   - Unfreeze everything, train all weights
   - Same lr for all (small lr!) or differential lr (small for early, larger for later)
   - Expensive, needs lots of data
   - Use when: very different domain or large labeled dataset

Learning rates for fine-tuning:
  Pretrained layers: lr = 1e-5 to 1e-4  (don't destroy learned features)
  New head:          lr = 1e-3 to 1e-2  (learn from scratch)
"""
print(tl_explanation)


# ── 2. Pretrained CNN from torchvision ───────────────────────
print("=" * 60)
print("2. PRETRAINED CNN — TORCHVISION")
print("=" * 60)

try:
    from torchvision.models import resnet18, ResNet18_Weights

    resnet_explanation = """
    ResNet-18: 18-layer deep CNN trained on ImageNet (1000 classes).
    Key innovation: SKIP CONNECTIONS (residual connections):
      output = F(x) + x   (adds input directly to output of each block)

    Why skip connections work:
      Without them: gradients vanish as they propagate through 18 layers.
      Skip connection = gradient highway — gradients flow directly back.
      Enables training much deeper networks (50, 101, 152 layers).
    """
    print(resnet_explanation)

    # Load pretrained ResNet-18
    resnet = resnet18(weights=ResNet18_Weights.DEFAULT)
    print(f"ResNet-18 loaded:")
    print(f"  Total params: {sum(p.numel() for p in resnet.parameters()):,}")

    # Inspect the final layer (what we'll replace)
    print(f"  Original fc: {resnet.fc}")
    print(f"  → Outputs 1000 classes (ImageNet)")

    # ── Feature extraction: freeze backbone ──────────────────
    for param in resnet.parameters():
        param.requires_grad = False   # freeze all

    # Replace final layer for our task (e.g., 5 disease classes)
    num_ftrs = resnet.fc.in_features   # 512
    resnet.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(num_ftrs, 5),        # 5 new classes
    )
    # Only the new head has requires_grad=True
    resnet.to(device)

    trainable = sum(p.numel() for p in resnet.parameters() if p.requires_grad)
    total     = sum(p.numel() for p in resnet.parameters())
    print(f"\nAfter feature extraction setup:")
    print(f"  Trainable:    {trainable:,} ({trainable/total*100:.1f}% of total)")
    print(f"  Frozen:       {total-trainable:,}")

    # Test forward pass
    x_img = torch.randn(4, 3, 224, 224).to(device)  # ImageNet input size
    with torch.no_grad():
        out = resnet(x_img)
    print(f"  Input:  {x_img.shape}  (4 images, RGB, 224×224)")
    print(f"  Output: {out.shape}  (4 images × 5 classes)")

    # ── Fine-tuning: unfreeze all, differential lr ────────────
    print("\n  Fine-tuning setup (differential learning rates):")
    for param in resnet.parameters():
        param.requires_grad = True   # unfreeze all

    optimizer = torch.optim.Adam([
        {"params": list(resnet.parameters())[:-2], "lr": 1e-5},   # backbone: small lr
        {"params": resnet.fc.parameters(),          "lr": 1e-3},   # head: larger lr
    ])
    print(f"  Backbone lr: 1e-5  (don't destroy pretrained features)")
    print(f"  Head lr:     1e-3  (learning from scratch)")

except ImportError:
    print("torchvision not installed. Install with: uv add torchvision")
    print("Continuing with Hugging Face examples...")


# ── 3. Hugging Face pipeline() — one-liner API ───────────────
print("\n" + "=" * 60)
print("3. HUGGING FACE PIPELINE() — ZERO-SHOT TASKS")
print("=" * 60)

hf_pipeline_explanation = """
pipeline() is Hugging Face's highest-level API.
One line of code for common NLP/vision tasks.
Downloads a pretrained model on first use.

Common tasks:
  "sentiment-analysis"       → positive / negative
  "text-classification"      → custom labels
  "ner" (named entity recognition) → find people, places, orgs
  "question-answering"       → answer a question from a context
  "summarization"            → condense a long text
  "translation_en_to_fr"     → translate
  "text-generation"          → GPT-like completion
  "zero-shot-classification" → classify without training
  "image-classification"     → classify an image
  "object-detection"         → find objects in an image
  "automatic-speech-recognition" → speech to text

pipeline() downloads models from huggingface.co/models
  Default models are small (100-400MB) and run on CPU.
"""
print(hf_pipeline_explanation)

try:
    from transformers import pipeline

    print("\n--- Sentiment Analysis ---")
    classifier = pipeline("sentiment-analysis", device=0 if torch.cuda.is_available() else -1)
    texts = [
        "I absolutely love this product! It's amazing.",
        "This is the worst experience I've ever had.",
        "It's okay, not great but not terrible either.",
    ]
    results = classifier(texts)
    for text, result in zip(texts, results):
        print(f"  [{result['label']} {result['score']:.2%}] '{text[:50]}'")

    print("\n--- Zero-Shot Classification (no training needed!) ---")
    zs_classifier = pipeline("zero-shot-classification", device=0 if torch.cuda.is_available() else -1)
    sequence = "The new iPhone 15 features a titanium frame and a 48MP camera"
    candidate_labels = ["technology", "sports", "finance", "politics", "entertainment"]
    result = zs_classifier(sequence, candidate_labels=candidate_labels)
    print(f"  Text: '{sequence[:60]}...'")
    for label, score in zip(result["labels"][:3], result["scores"][:3]):
        print(f"  {label:15s}: {score:.4f}")

except ImportError:
    print("transformers not installed. Install with: uv add transformers")
    print("Showing code pattern only...")

    zero_shot_code = """
# Install: uv add transformers
from transformers import pipeline

# Sentiment analysis
classifier = pipeline("sentiment-analysis")
result = classifier("I love this product!")
# [{'label': 'POSITIVE', 'score': 0.9998}]

# Zero-shot classification
zs = pipeline("zero-shot-classification")
result = zs("This is about Python programming",
            candidate_labels=["tech", "sports", "finance"])
# Returns ranked labels with confidence scores — no fine-tuning!

# Named entity recognition
ner = pipeline("ner", grouped_entities=True)
result = ner("My name is John and I work at Google in London")
# [{'entity_group': 'PER', 'word': 'John'},
#  {'entity_group': 'ORG', 'word': 'Google'},
#  {'entity_group': 'LOC', 'word': 'London'}]
"""
    print(zero_shot_code)


# ── 4. AutoTokenizer + AutoModel — custom use ────────────────
print("\n" + "=" * 60)
print("4. AUTOTOKENIZER + AUTOMODEL — CUSTOM INFERENCE")
print("=" * 60)

auto_explanation = """
For full control (custom tasks, fine-tuning), use:
  AutoTokenizer: converts text → token IDs
  AutoModel:     the transformer model itself

Tokenization: text → token IDs
  "Hello world" → [101, 7592, 2088, 102]  (BERT tokenization)

  Tokenizer handles:
    - Splitting text into sub-word tokens (BPE, WordPiece)
    - Adding special tokens ([CLS], [SEP], [PAD])
    - Padding/truncating to a fixed length
    - Returning attention_mask (1 for real token, 0 for padding)

output.last_hidden_state: (batch, seq_len, hidden_size)
  = contextual representation of EACH token

output.pooler_output: (batch, hidden_size)
  = [CLS] token representation — sentence-level embedding
  Use this for classification tasks
"""
print(auto_explanation)

try:
    from transformers import AutoTokenizer, AutoModel

    model_name = "distilbert-base-uncased"  # small, fast BERT variant
    print(f"\nLoading {model_name}...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    bert_model = AutoModel.from_pretrained(model_name)
    bert_model.eval()

    texts = ["I love PyTorch!", "Deep learning is fascinating."]
    encoded = tokenizer(texts, padding=True, truncation=True, return_tensors="pt")

    print(f"\nTokenizer output:")
    print(f"  input_ids shape:      {encoded['input_ids'].shape}")
    print(f"  attention_mask shape: {encoded['attention_mask'].shape}")
    print(f"\n  Tokens for '{texts[0]}':")
    print(f"  {tokenizer.convert_ids_to_tokens(encoded['input_ids'][0].tolist())}")

    with torch.no_grad():
        output = bert_model(**encoded)

    print(f"\nBERT output:")
    print(f"  last_hidden_state: {output.last_hidden_state.shape}  (batch=2, seq=?, hidden=768)")
    print(f"  pooler_output:     {output.pooler_output.shape}      (batch=2, hidden=768 — use for classification)")

    # Cosine similarity between the two sentences' embeddings
    emb1 = output.pooler_output[0]
    emb2 = output.pooler_output[1]
    sim = torch.cosine_similarity(emb1.unsqueeze(0), emb2.unsqueeze(0))
    print(f"\n  Cosine similarity between two sentences: {sim.item():.4f}")

except ImportError:
    print("transformers not installed. Pattern:")
    print("""
  from transformers import AutoTokenizer, AutoModel

  tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
  model     = AutoModel.from_pretrained("distilbert-base-uncased")

  inputs  = tokenizer(["Hello world"], return_tensors="pt")
  outputs = model(**inputs)
  embeddings = outputs.pooler_output   # (batch, 768)
""")


# ── 5. Fine-tuning a classifier on BERT ──────────────────────
print("\n" + "=" * 60)
print("5. BERT + CUSTOM CLASSIFICATION HEAD")
print("=" * 60)

bert_classifier_code = """
Standard pattern for fine-tuning BERT for classification:

  from transformers import AutoTokenizer, AutoModelForSequenceClassification
  import torch.optim as optim

  model = AutoModelForSequenceClassification.from_pretrained(
      "distilbert-base-uncased",
      num_labels=2,   # binary classification
  )
  tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")

  # or build your own head:
  class BertClassifier(nn.Module):
      def __init__(self, bert, n_classes):
          super().__init__()
          self.bert = bert
          self.dropout = nn.Dropout(0.3)
          self.fc = nn.Linear(768, n_classes)  # 768 = BERT hidden size

      def forward(self, input_ids, attention_mask):
          out = self.bert(input_ids, attention_mask=attention_mask)
          pooled = out.pooler_output      # (batch, 768)
          return self.fc(self.dropout(pooled))

  # Training loop is identical to what we wrote in lesson 3!
  # Loss: nn.CrossEntropyLoss()
  # Optimizer: AdamW (lr=2e-5 for BERT is standard)

Model selection guide:
  distilbert-base-uncased:     small, fast, 66M params (good start)
  bert-base-uncased:           standard, 110M params
  roberta-base:                better than BERT on most tasks, 125M params
  bert-large-uncased:          slower, stronger, 340M params
  sentence-transformers/...:   optimized for sentence embeddings
"""
print(bert_classifier_code)

print("\n" + "=" * 60)
print("TRANSFER LEARNING DECISION GUIDE")
print("=" * 60)

guide = """
START with a pretrained model — always. Never train from scratch.

  | Data Amount   | Domain Similar  | Strategy                     |
  |---------------|-----------------|------------------------------|
  | < 1K samples  | yes             | Feature extraction (frozen)  |
  | < 1K samples  | no              | Feature extraction + augment |
  | 1K-10K        | yes             | Fine-tune last few layers    |
  | 1K-10K        | no              | Fine-tune all layers (lr=1e-5)|
  | > 10K         | any             | Full fine-tuning             |

Computer Vision:
  → torchvision pretrained models (ResNet, EfficientNet, ViT)
  → Use data augmentation (flips, crops, color jitter)

NLP:
  → Hugging Face BERT/RoBERTa for understanding tasks
  → GPT for generation tasks
  → sentence-transformers for embeddings

Hugging Face model sizes:
  DistilBERT: 66M params, 60% faster than BERT, 97% performance
  BERT base:  110M params, solid baseline
  GPT-2:      124M params, generation
  Flan-T5:    250M params, instruction-tuned, versatile
"""
print(guide)
print("Lesson 5 complete — now run the project!")
