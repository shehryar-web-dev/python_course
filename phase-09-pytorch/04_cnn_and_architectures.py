"""
Phase 9 — Lesson 4: CNN and Key Neural Network Architectures

Architectures you need to know:
  1. MLP — fully connected, tabular data
  2. CNN — images, spatial patterns
  3. RNN/LSTM — sequences (text, time series)
  4. Transformer architecture — modern standard for everything

Understanding WHY each architecture exists is more important
than memorizing the implementation details.

Run: python 04_cnn_and_architectures.py
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(42)
print(f"Device: {device}")


# ── 1. Why not MLP for images? ────────────────────────────────
print("\n" + "=" * 60)
print("1. WHY NOT MLP FOR IMAGES?")
print("=" * 60)

mlp_problem = """
Problem with MLP on images (e.g., 32×32 color image):
  Flattened size: 32 × 32 × 3 = 3072 inputs
  First hidden layer with 512 neurons: 3072 × 512 = 1,572,864 parameters

  A 224×224 image → 150,528 inputs → millions of params in first layer alone.

  But bigger problem: NO SPATIAL AWARENESS.
  A cat in the top-left vs bottom-right is treated as completely different.
  MLP has no concept of "nearby pixels are related."

CNN solution:
  Instead of connecting every input to every neuron:
  Apply small filters (kernels) that slide across the image.
  Each filter learns ONE pattern (edge, curve, color gradient, etc.)
  The filter is applied at EVERY position → shared weights.

  Filter (3×3) on image: 9 weights instead of thousands.
  Translation equivariant: detects the pattern WHEREVER it appears.
"""
print(mlp_problem)


# ── 2. CNN Layers ─────────────────────────────────────────────
print("=" * 60)
print("2. CONVOLUTIONAL LAYERS")
print("=" * 60)

conv_explanation = """
nn.Conv2d(in_channels, out_channels, kernel_size, stride, padding):
  in_channels:  depth of input (1 for grayscale, 3 for RGB)
  out_channels: number of filters to learn (depth of output)
  kernel_size:  filter size (3 = 3×3 filter)
  stride:       how many pixels to slide at each step (1 = move 1 pixel)
  padding:      add zeros around edges to preserve spatial size

Output size formula:
  H_out = (H_in + 2×padding - kernel_size) / stride + 1

nn.MaxPool2d(kernel_size, stride):
  Takes the max value in each kernel_size×kernel_size window.
  Reduces spatial dimensions: 28×28 → 14×14 with Pool(2,2)
  Provides translation invariance and reduces computation.

nn.BatchNorm2d(num_features):
  Normalizes each channel across the batch.
  Stabilizes training, allows higher learning rates.

Typical CNN block pattern:
  Conv2d → BatchNorm2d → ReLU → MaxPool2d
"""
print(conv_explanation)

# Conv2d in action
batch_size, channels, H, W = 4, 3, 32, 32
x_img = torch.randn(batch_size, channels, H, W)
print(f"Input image batch: {x_img.shape}  (N, C, H, W)")

# Single conv layer
conv = nn.Conv2d(in_channels=3, out_channels=16, kernel_size=3, padding=1)
out  = conv(x_img)
print(f"\nAfter Conv2d(3, 16, 3, padding=1):")
print(f"  Output: {out.shape}  (N=4, C=16 filters, H=32, W=32)")
print(f"  Parameters: {sum(p.numel() for p in conv.parameters()):,}")
print(f"  = 16 filters × (3×3×3 weights + 1 bias) = {16*(3*3*3+1)}")

# Pooling
pool = nn.MaxPool2d(kernel_size=2, stride=2)
pooled = pool(out)
print(f"\nAfter MaxPool2d(2):")
print(f"  Output: {pooled.shape}  (32×32 → 16×16)")


# ── 3. Full CNN for image classification ─────────────────────
print("\n" + "=" * 60)
print("3. FULL CNN — IMAGE CLASSIFIER")
print("=" * 60)

class CNN(nn.Module):
    """
    CNN for classifying 32×32 images into 10 classes (like CIFAR-10).

    Architecture:
      Conv Block 1: 3 channels → 32 feature maps, 32×32 → 16×16
      Conv Block 2: 32 → 64 feature maps, 16×16 → 8×8
      Conv Block 3: 64 → 128 feature maps, 8×8 → 4×4
      Flatten → FC layers → 10 classes
    """
    def __init__(self, num_classes: int = 10):
        super().__init__()

        self.features = nn.Sequential(
            # Block 1
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),            # 32×32 → 16×16

            # Block 2
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),            # 16×16 → 8×8

            # Block 3
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2),            # 8×8 → 4×4
        )

        self.classifier = nn.Sequential(
            nn.Flatten(),               # (N, 128, 4, 4) → (N, 2048)
            nn.Linear(128 * 4 * 4, 512),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(512, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.features(x)
        x = self.classifier(x)
        return x


cnn = CNN(num_classes=10).to(device)
print(cnn)

total_params = sum(p.numel() for p in cnn.parameters())
print(f"\nTotal parameters: {total_params:,}")

x_batch = torch.randn(8, 3, 32, 32).to(device)  # batch of 8 CIFAR-like images
with torch.no_grad():
    out = cnn(x_batch)
print(f"Input:  {x_batch.shape}")
print(f"Output: {out.shape}   (8 images × 10 class scores)")


# ── 4. RNN / LSTM — for sequences ────────────────────────────
print("\n" + "=" * 60)
print("4. RNN / LSTM — SEQUENCE MODELS")
print("=" * 60)

rnn_explanation = """
Problem: MLP and CNN ignore ORDER and VARIABLE LENGTH.
  "The cat sat on the mat" ≠ "The mat sat on the cat"
  Sequences can be 10 or 1000 tokens long.

RNN (Recurrent Neural Network):
  Processes one token at a time, keeping a HIDDEN STATE (memory).
  h_t = tanh(W_h × h_{t-1} + W_x × x_t + b)

  Problem: vanishing gradients for long sequences.
  Gradients from step 100 barely affect step 1.

LSTM (Long Short-Term Memory):
  Adds a CELL STATE — a "long-term memory" conveyor belt.
  Gates (forget, input, output) control what info flows through.
  Solves the long-term dependency problem.

GRU (Gated Recurrent Unit):
  Simpler than LSTM, similar performance, faster.
  Common choice when memory is constrained.

Note: Transformers have largely replaced RNNs for NLP,
but RNNs still appear in time-series forecasting.

PyTorch input format: (seq_len, batch_size, input_size)
  OR (batch_size, seq_len, input_size) with batch_first=True
"""
print(rnn_explanation)

class SentimentLSTM(nn.Module):
    """Binary sentiment classifier using LSTM."""
    def __init__(self, vocab_size: int, embed_dim: int, hidden_dim: int, n_layers: int = 2):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            input_size=embed_dim,
            hidden_size=hidden_dim,
            num_layers=n_layers,
            batch_first=True,           # input: (batch, seq, features)
            dropout=0.3,                # dropout between LSTM layers
            bidirectional=True,         # process sequence in both directions
        )
        self.dropout = nn.Dropout(0.3)
        # ×2 because bidirectional: forward + backward hidden states concatenated
        self.fc = nn.Linear(hidden_dim * 2, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch, seq_len) — token indices
        embedded = self.dropout(self.embedding(x))    # (batch, seq, embed_dim)
        lstm_out, (hidden, cell) = self.lstm(embedded)
        # Use last hidden state from both directions
        # hidden shape: (n_layers * 2, batch, hidden_dim)
        hidden = torch.cat([hidden[-2], hidden[-1]], dim=1)  # (batch, hidden*2)
        hidden = self.dropout(hidden)
        out = self.fc(hidden)
        return out.squeeze(-1)   # (batch,)

lstm_model = SentimentLSTM(vocab_size=10000, embed_dim=100, hidden_dim=128).to(device)
print(f"\nLSTM model parameters: {sum(p.numel() for p in lstm_model.parameters()):,}")

# Simulate a batch of tokenized sentences (batch=4, seq_len=20)
x_seq = torch.randint(0, 10000, (4, 20)).to(device)
with torch.no_grad():
    out = lstm_model(x_seq)
print(f"Input:  {x_seq.shape}  (batch=4, seq_len=20 tokens)")
print(f"Output: {out.shape}   (4 sentiment scores)")


# ── 5. The Transformer architecture ──────────────────────────
print("\n" + "=" * 60)
print("5. TRANSFORMER — THE MODERN STANDARD")
print("=" * 60)

transformer_explanation = """
Transformers (2017, "Attention Is All You Need") replaced RNNs for NLP
and are now the dominant architecture in vision, audio, and multimodal AI.

WHY better than LSTM:
  - Parallelizable: process all positions simultaneously (not sequential)
  - Long-range dependencies: any two tokens can directly attend to each other
  - Scalable: more data + more compute → better (scaling laws)

KEY MECHANISM: Self-Attention
  For each token, compute HOW MUCH to attend to every other token.
  "When processing 'it' in 'The cat sat on the mat, it was soft',
  self-attention figures out that 'it' refers to 'cat'."

  Attention(Q, K, V) = softmax(QK^T / √d_k) × V
  Q = Query (what am I looking for?)
  K = Key   (what do I offer?)
  V = Value (what do I actually provide if attended to?)

Multi-Head Attention:
  Run attention in parallel with different weight matrices H times.
  Each head learns different relationship types.

Position Encoding:
  Unlike LSTM, Transformer has no inherent sense of order.
  Add positional embeddings to token embeddings to inject position info.

BERT = bidirectional encoder (fills in [MASK] tokens)
GPT  = unidirectional decoder (predicts next token)

You don't need to implement Transformers from scratch.
Hugging Face gives you 50,000+ pretrained models out of the box.
"""
print(transformer_explanation)

# Simplified self-attention to understand the math
class SelfAttention(nn.Module):
    """Minimal single-head self-attention for understanding."""
    def __init__(self, d_model: int):
        super().__init__()
        self.d_model = d_model
        self.Q = nn.Linear(d_model, d_model, bias=False)
        self.K = nn.Linear(d_model, d_model, bias=False)
        self.V = nn.Linear(d_model, d_model, bias=False)

    def forward(self, x: torch.Tensor) -> tuple:
        # x: (batch, seq_len, d_model)
        q = self.Q(x)   # queries
        k = self.K(x)   # keys
        v = self.V(x)   # values

        # Attention scores: (batch, seq, seq)
        scale = self.d_model ** 0.5
        scores = torch.matmul(q, k.transpose(-2, -1)) / scale
        weights = F.softmax(scores, dim=-1)   # each row sums to 1

        # Weighted sum of values
        out = torch.matmul(weights, v)        # (batch, seq, d_model)
        return out, weights

d_model = 64
attn = SelfAttention(d_model).to(device)
x_seq = torch.randn(2, 5, d_model).to(device)   # batch=2, seq=5, features=64

with torch.no_grad():
    attn_out, attn_weights = attn(x_seq)

print(f"\nSelf-attention demo:")
print(f"  Input:  {x_seq.shape}     (batch=2, seq_len=5, d_model=64)")
print(f"  Output: {attn_out.shape}  (same shape)")
print(f"  Weights:{attn_weights.shape}  (each token attends to all 5 tokens)")
print(f"\n  Attention weights for first sample, first token:")
print(f"  {attn_weights[0, 0].numpy().round(3)}  (sum = {attn_weights[0,0].sum().item():.2f})")

print("\nLesson 4 complete — run lesson 5 for transfer learning & Hugging Face!")
