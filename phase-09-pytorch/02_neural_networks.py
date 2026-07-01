"""
Phase 9 — Lesson 2: Neural Networks with nn.Module

Every PyTorch model is a subclass of nn.Module.

Key concepts:
  - Layers (nn.Linear, nn.ReLU, nn.Dropout, etc.)
  - forward() method — the computation graph
  - .parameters() — returns all learnable weights
  - nn.Sequential — shorthand for simple stacks

JS comparison:
  nn.Module ≈ a class with a `run(input)` method
  parameters ≈ the class properties that get updated during training

Run: python 02_neural_networks.py
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(42)

# ── 1. The building blocks — layers ───────────────────────────
print("=" * 60)
print("1. LAYER TYPES")
print("=" * 60)

layers_explanation = """
nn.Linear(in_features, out_features):
  Fully connected (dense) layer.
  y = X·W^T + b   (W is learnable weight matrix, b is bias)
  Like a single neuron layer: each output is a weighted sum of all inputs.

Activation functions (add non-linearity):
  nn.ReLU():    max(0, x)             — most common, cheap, works well
  nn.Sigmoid(): 1/(1+e^-x)           — output (0,1), binary classification
  nn.Tanh():    (e^x-e^-x)/(e^x+e^-x) — output (-1,1), sometimes RNNs
  nn.Softmax(): exp(x_i)/Σexp(x_j)   — output probabilities summing to 1

Regularization layers:
  nn.Dropout(p=0.5): randomly zeros p fraction of activations during training
  nn.BatchNorm1d(n): normalizes batch to mean=0, std=1 per feature
                     (makes training faster and more stable)
"""
print(layers_explanation)

# Explore a Linear layer
linear = nn.Linear(4, 2)  # 4 inputs → 2 outputs
print(f"Linear(4, 2):")
print(f"  weight shape:  {linear.weight.shape}  (out_features × in_features)")
print(f"  bias shape:    {linear.bias.shape}")
print(f"  parameters:    {sum(p.numel() for p in linear.parameters())}")

x = torch.randn(8, 4)  # batch of 8 samples, 4 features each
out = linear(x)
print(f"  Input  shape:  {x.shape}")
print(f"  Output shape:  {out.shape}")

# Activation functions
relu    = nn.ReLU()
sigmoid = nn.Sigmoid()
softmax = nn.Softmax(dim=-1)

demo = torch.tensor([-2.0, -1.0, 0.0, 1.0, 2.0])
print(f"\nActivation demos on {demo.numpy()}:")
print(f"  ReLU:    {relu(demo).numpy()}")
print(f"  Sigmoid: {sigmoid(demo).numpy().round(3)}")


# ── 2. Your first nn.Module ───────────────────────────────────
print("\n" + "=" * 60)
print("2. SUBCLASSING nn.Module")
print("=" * 60)

class_explanation = """
Three rules for subclassing nn.Module:
  1. Call super().__init__() in __init__
  2. Assign layers as class attributes (PyTorch registers them as parameters)
  3. Define forward() — what happens during the forward pass

  Backward pass (gradients) is computed AUTOMATICALLY by autograd.
  You never implement backward() — PyTorch handles it.
"""
print(class_explanation)

class SimpleMLP(nn.Module):
    """
    Multilayer Perceptron: input → hidden → output
    Architecture: input_dim → 64 → 32 → output_dim
    """
    def __init__(self, input_dim: int, hidden_dim: int, output_dim: int):
        super().__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.fc3 = nn.Linear(hidden_dim // 2, output_dim)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(p=0.3)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.relu(self.fc1(x))
        x = self.dropout(x)           # only active in training mode
        x = self.relu(self.fc2(x))
        x = self.fc3(x)               # raw logits — no activation on final layer
        return x


model = SimpleMLP(input_dim=10, hidden_dim=64, output_dim=3)
model.to(device)

print(model)
total_params = sum(p.numel() for p in model.parameters())
trainable    = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"\nTotal parameters:     {total_params:,}")
print(f"Trainable parameters: {trainable:,}")

# Forward pass
x = torch.randn(16, 10).to(device)   # batch of 16, 10 features
model.eval()                          # disable dropout for this test
with torch.no_grad():
    logits = model(x)

print(f"\nInput shape:  {x.shape}")
print(f"Output shape: {logits.shape}   (batch=16, classes=3)")
print(f"Logits (first sample): {logits[0].numpy() if device == 'cpu' else logits[0].cpu().numpy()}")


# ── 3. nn.Sequential — shorthand ─────────────────────────────
print("\n" + "=" * 60)
print("3. nn.Sequential — CONCISE STACKING")
print("=" * 60)

seq_explanation = """
For simple feed-forward networks, nn.Sequential is cleaner.
Layers are called in order: input → layer1 → layer2 → ... → output.

When to use nn.Module subclass (preferred for complex nets):
  - Skip connections (ResNet-style: output = f(x) + x)
  - Multiple inputs/outputs
  - Custom layer logic
  - Attention mechanisms

When nn.Sequential is fine:
  - Simple linear stack
  - Prototype / learning
"""
print(seq_explanation)

seq_model = nn.Sequential(
    nn.Linear(10, 64),
    nn.ReLU(),
    nn.Dropout(0.3),
    nn.Linear(64, 32),
    nn.ReLU(),
    nn.Linear(32, 3),
)
seq_model.to(device)
print(f"Sequential model:\n{seq_model}")

# Both produce same shape output
with torch.no_grad():
    seq_model.eval()
    out = seq_model(x)
print(f"\nOutput shape: {out.shape}")


# ── 4. Loss functions ─────────────────────────────────────────
print("\n" + "=" * 60)
print("4. LOSS FUNCTIONS")
print("=" * 60)

loss_explanation = """
Loss function measures HOW WRONG the model's prediction is.
This is what gradient descent minimizes.

Classification:
  nn.CrossEntropyLoss():
    Combines log-softmax + negative log-likelihood.
    Input: raw logits (not softmax!), shape (batch, n_classes)
    Target: class indices (NOT one-hot), shape (batch,)
    ← Use for multi-class classification (the standard choice)

  nn.BCEWithLogitsLoss():
    Binary cross-entropy. Input: raw logits, target: 0.0 or 1.0
    ← Use for binary classification or multi-label (multiple labels per sample)

Regression:
  nn.MSELoss():   Mean Squared Error (penalizes outliers more)
  nn.L1Loss():    Mean Absolute Error (robust to outliers)
  nn.HuberLoss(): combination of MSE and MAE

IMPORTANT: CrossEntropyLoss expects RAW LOGITS (no softmax applied before it).
  ❌ loss = criterion(softmax(logits), targets)   # wrong! double-softmax
  ✅ loss = criterion(logits, targets)            # correct
"""
print(loss_explanation)

criterion = nn.CrossEntropyLoss()

logits  = torch.tensor([[2.0, 0.5, -1.0],   # predicts class 0 confidently
                         [0.1, 3.0,  0.2]])  # predicts class 1 confidently
targets = torch.tensor([0, 1])                # correct labels

loss = criterion(logits, targets)
print(f"Logits:\n{logits}")
print(f"Targets: {targets}")
print(f"Loss: {loss.item():.4f}  (low = model is correct)")

# High loss example
wrong_logits = torch.tensor([[2.0, 0.5, -1.0],
                              [0.1, 0.2,  3.0]])   # predicts class 2, true=1
wrong_loss = criterion(wrong_logits, targets)
print(f"\nWrong predictions loss: {wrong_loss.item():.4f}  (higher = worse)")


# ── 5. train() vs eval() mode ────────────────────────────────
print("\n" + "=" * 60)
print("5. TRAIN MODE vs EVAL MODE")
print("=" * 60)

mode_explanation = """
model.train():
  - Dropout ACTIVE: randomly zeros neurons (regularization)
  - BatchNorm uses BATCH statistics
  - Call before training loop

model.eval():
  - Dropout DISABLED: all neurons active, deterministic output
  - BatchNorm uses RUNNING MEAN/STD (learned from training)
  - Call before validation and inference

with torch.no_grad():
  - Disables gradient tracking
  - Faster, less memory
  - Use ALWAYS during eval/inference (not during training!)

Common pattern:
  model.train()
  for batch in train_loader:
      optimizer.zero_grad()
      output = model(batch)
      loss = criterion(output, labels)
      loss.backward()
      optimizer.step()

  model.eval()
  with torch.no_grad():
      for batch in val_loader:
          output = model(batch)
"""
print(mode_explanation)

model_demo = nn.Sequential(nn.Linear(5, 10), nn.ReLU(), nn.Dropout(0.5), nn.Linear(10, 2))
x_demo = torch.ones(3, 5)

model_demo.train()
out1 = model_demo(x_demo)
out2 = model_demo(x_demo)
print(f"Training mode (dropout active):")
print(f"  Same input, run 1: {out1[0].detach().numpy().round(3)}")
print(f"  Same input, run 2: {out2[0].detach().numpy().round(3)}  ← different! (random dropout)")

model_demo.eval()
with torch.no_grad():
    out3 = model_demo(x_demo)
    out4 = model_demo(x_demo)
print(f"\nEval mode (dropout disabled):")
print(f"  Same input, run 1: {out3[0].numpy().round(3)}")
print(f"  Same input, run 2: {out4[0].numpy().round(3)}  ← identical (deterministic)")

print("\nLesson 2 complete — run lesson 3 for the training loop!")
