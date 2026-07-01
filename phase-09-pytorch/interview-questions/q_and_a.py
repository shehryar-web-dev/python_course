"""
Phase 9 — PyTorch & Deep Learning Interview Questions & Answers
Run: python q_and_a.py

Q1. What is the vanishing gradient problem? How do ReLU and skip connections fix it?
Q2. What is the difference between model.train() and model.eval()?
Q3. Why do we call optimizer.zero_grad() before each training step?
Q4. What is attention and why is it the core of transformer models?
Q5. When would you use transfer learning vs training from scratch?
Q6. What is the difference between parameters and hyperparameters in PyTorch?
Q7. What is the purpose of DataLoader and why use mini-batches?
Q8. How would you debug a model that isn't learning (loss doesn't decrease)?
"""
import torch
import torch.nn as nn
import numpy as np

torch.manual_seed(42)

# ── Q1 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q1: Vanishing Gradients — ReLU and Skip Connections")
print("=" * 60)

Q1 = """
PROBLEM — Vanishing Gradients:
  During backpropagation, gradients are multiplied layer by layer.
  Sigmoid activation: derivative is at most 0.25.
  After 20 layers: 0.25^20 ≈ 10^-12 → gradient is effectively ZERO.
  Early layers receive almost no gradient → they don't learn → deep nets fail.

SOLUTION 1 — ReLU (Rectified Linear Unit):
  f(x) = max(0, x)
  Derivative = 1 when x > 0 (gradient passes through unchanged!)
  No squashing in the positive range → gradients don't vanish.

  Dead ReLU problem: if all inputs to a neuron are negative,
  gradient = 0 forever. Fix: LeakyReLU, ELU, GELU.

SOLUTION 2 — Skip / Residual Connections (ResNet, 2015):
  output = F(x) + x   (add input directly to output of each block)

  Gradient flows through BOTH the residual connection AND the block.
  The x path is a gradient highway — ∂(x)/∂x = 1 always.
  Gradient can skip layers that aren't helpful → deep nets work.

  This is why ResNet-152 (152 layers) outperforms plain 18-layer nets.

Transformers use residual connections too:
  output = LayerNorm(x + SelfAttention(x))
"""
print(Q1)

# Demonstrate ReLU gradient
x = torch.tensor([-2.0, -1.0, 0.5, 1.0, 2.0], requires_grad=True)
y = torch.relu(x).sum()
y.backward()
print(f"ReLU input:   {x.data.numpy()}")
print(f"ReLU grad:    {x.grad.numpy()}  ← 1 where x>0, 0 where x≤0 (no squashing)")

# Sigmoid gradient comparison
x2 = torch.tensor([-2.0, -1.0, 0.5, 1.0, 2.0], requires_grad=True)
y2 = torch.sigmoid(x2).sum()
y2.backward()
print(f"\nSigmoid input: {x2.data.numpy()}")
print(f"Sigmoid grad:  {x2.grad.numpy().round(4)}  ← all < 0.25 (squashing!)")
print()


# ── Q2 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q2: model.train() vs model.eval()")
print("=" * 60)

Q2 = """
model.train():
  - Dropout layers: ACTIVE (randomly zero neurons)
  - BatchNorm: uses BATCH statistics (mean/var of current batch)
  - Gradient tracking: still controlled by torch.no_grad()
  Call before the training loop.

model.eval():
  - Dropout: DISABLED (all neurons active, deterministic output)
  - BatchNorm: uses RUNNING statistics (accumulated from training)
  - Does NOT disable gradient computation (pair with torch.no_grad())
  Call before validation and inference.

with torch.no_grad():
  - Disables gradient computation (no autograd graph built)
  - Less memory, faster
  - Use during eval and inference

COMMON MISTAKE: Calling model.eval() but forgetting torch.no_grad()
→ Wastes memory (builds computation graph) but results are still correct.

CRITICAL MISTAKE: Forgetting model.eval() during validation
→ Dropout active → non-deterministic, lower val accuracy
→ BatchNorm uses noisy batch stats → wrong normalization

Example pattern:
  for epoch in range(epochs):
      model.train()
      for x, y in train_loader: ...  # dropout active

      model.eval()
      with torch.no_grad():
          for x, y in val_loader: ...  # deterministic
"""
print(Q2)

demo = nn.Sequential(nn.Linear(5, 20), nn.ReLU(), nn.Dropout(0.9), nn.Linear(20, 2))
x = torch.ones(3, 5)

demo.train()
out1 = demo(x)
out2 = demo(x)
print(f"train() mode: same input, two runs differ: {not torch.allclose(out1, out2)}")

demo.eval()
with torch.no_grad():
    out3 = demo(x)
    out4 = demo(x)
print(f"eval() mode:  same input, two runs equal:  {torch.allclose(out3, out4)}")
print()


# ── Q3 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q3: Why optimizer.zero_grad() before each step?")
print("=" * 60)

Q3 = """
PyTorch ACCUMULATES gradients in tensor.grad by default.
  loss.backward() ADDS to .grad, it does not replace it.

Why accumulation is the default:
  Gradient accumulation: when your batch doesn't fit in memory,
  you can split it into micro-batches and accumulate gradients
  before calling optimizer.step() once.

  # Gradient accumulation pattern:
  ACCUM = 4  # accumulate over 4 mini-batches
  for i, (x, y) in enumerate(loader):
      out  = model(x)
      loss = criterion(out, y) / ACCUM  # normalize
      loss.backward()                   # ACCUMULATE
      if (i + 1) % ACCUM == 0:
          optimizer.step()              # update once every 4 batches
          optimizer.zero_grad()         # clear for next accumulation

Without zero_grad():
  Every backward() call adds more gradient → gradients keep growing
  → updates become huge → loss explodes → model diverges.

Where to place zero_grad():
  ✅ BEFORE forward pass (clear before each new computation)
  ✅ AFTER optimizer.step() (clear after update)
  Both work; "before forward" is the most common style.
"""
print(Q3)

w = torch.tensor(1.0, requires_grad=True)
for step in range(3):
    y = w * 2
    y.backward()
    print(f"  Step {step+1}: w.grad = {w.grad}  (ACCUMULATES without zero_grad!)")

w.grad.zero_()
print(f"  After zero_(): w.grad = {w.grad}")
print()


# ── Q4 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q4: What is Attention?")
print("=" * 60)

Q4 = """
Self-Attention: each token looks at ALL other tokens to build its contextual representation.
  "The animal didn't cross the street because it was too tired."
  When processing "it", attention helps the model figure out "it" = "animal" not "street".

Mechanism:
  For each token, compute Q (query), K (key), V (value) projections.
  Attention score: how much does token i attend to token j?
  score(i, j) = (Q_i · K_j) / √d_k
  weights = softmax(scores)           # normalize to sum=1
  output_i = Σ weights_ij × V_j      # weighted sum of values

Why it beats RNNs:
  RNN: information must pass through N intermediate hidden states to get from position 1 to N.
  Attention: any two tokens connect DIRECTLY (O(1) path length) regardless of distance.
  Also fully parallelizable across sequence positions.

Multi-Head Attention:
  Run attention H times with different Q/K/V projection matrices.
  Each "head" can specialize:
    Head 1: syntactic relationships (subject-verb)
    Head 2: coreference (it → animal)
    Head 3: positional patterns
  Concatenate all heads, project down: richer representation.

Scaled by √d_k:
  Prevents softmax from entering regions with near-zero gradients.
  Large d_k → dot products grow → softmax saturates.

Query/Key/Value intuition (database analogy):
  Query: what am I looking for?
  Key:   what do I offer? (matched against queries)
  Value: what do I give if selected?
"""
print(Q4)

# Minimal self-attention demo
d_k = 4
Q = torch.tensor([[1.0, 0.0, 1.0, 0.0],   # token 0 query
                   [0.0, 1.0, 0.0, 1.0]])   # token 1 query
K = Q.clone()                                # same as Q for self-attention
V = torch.tensor([[1.0, 2.0, 3.0, 4.0],
                   [5.0, 6.0, 7.0, 8.0]])

scores  = (Q @ K.T) / (d_k ** 0.5)
weights = torch.softmax(scores, dim=-1)
output  = weights @ V

print(f"Attention weights (which tokens each token attends to):")
print(f"  {weights.detach().numpy().round(3)}")
print(f"  Row 0: token 0 attends with weights {weights[0].detach().numpy().round(3)}")
print()


# ── Q5 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q5: Transfer Learning vs Training from Scratch")
print("=" * 60)

Q5 = """
ALWAYS start with transfer learning. Training from scratch is very rarely better.

Transfer Learning:
  ✅ Converges faster (10-100× fewer training steps)
  ✅ Better performance with less data
  ✅ Only need to fine-tune, not rebuild low-level features
  ✅ Requires less compute and data

When transfer learning works best:
  - Image tasks: ImageNet pretrained models (ResNet, EfficientNet, ViT)
  - NLP tasks: BERT, RoBERTa, GPT variants from Hugging Face
  - Audio: wav2vec, Whisper

When you MIGHT train from scratch:
  - Very different domain (satellite images, medical scans, protein sequences)
    → but even then, try transfer learning first!
  - You have hundreds of millions of examples
  - The pretrained modality doesn't match (e.g., no pretrained model for your sensor type)

Fine-tuning strategies:
  Frozen backbone: train only the head
    → fast, needs ~100s of samples per class
  Partial unfreeze: train last N layers + head
    → moderate compute, needs ~1K+ samples
  Full fine-tune with differential lr:
    early layers: lr=1e-5 (preserve general features)
    later layers: lr=1e-4
    head:         lr=1e-3
    → best accuracy, needs most data

Evidence: ImageNet pretrained ResNet consistently beats from-scratch
  even when the target domain is quite different.
"""
print(Q5)


# ── Q6 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q6: Parameters vs Hyperparameters in PyTorch")
print("=" * 60)

Q6 = """
Parameters: LEARNED during training (weights stored in model)
  - model.parameters() returns them
  - Stored in tensors with requires_grad=True
  - Updated by optimizer.step()

Hyperparameters: SET by developer BEFORE training
  - Learning rate, batch size, number of epochs
  - Number of layers, hidden dimension, dropout rate
  - Optimizer type (Adam vs SGD)
  - Weight decay, momentum

In PyTorch:
  parameters → live in model.state_dict()
  hyperparameters → live in your code, passed to constructors

Registering parameters correctly:
  ✅ self.fc = nn.Linear(10, 5)          # registered as parameter
  ✅ self.W = nn.Parameter(torch.randn(10, 5))  # explicit parameter
  ❌ self.W = torch.randn(10, 5)         # NOT registered! Optimizer ignores it.
"""
print(Q6)

class MyNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc = nn.Linear(4, 2)
        self.registered   = nn.Parameter(torch.zeros(3))
        self.unregistered = torch.zeros(3)  # not tracked!

    def forward(self, x):
        return self.fc(x)

net = MyNet()
param_names = [name for name, _ in net.named_parameters()]
print(f"Registered params: {param_names}")
print(f"'unregistered' in params: {'unregistered' in str(param_names)}")
print()


# ── Q7 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q7: DataLoader — Why Mini-Batches?")
print("=" * 60)

Q7 = """
DataLoader wraps a Dataset and handles:
  - Batching: groups samples into mini-batches
  - Shuffling: randomizes order each epoch (reduces overfitting)
  - Parallel loading: num_workers > 0 loads data while GPU trains

Why mini-batches?

Full batch gradient descent (all data at once):
  + Exact gradient → stable convergence direction
  - Might not fit in memory (millions of samples)
  - Slow: one gradient update per epoch
  - Often gets stuck in local minima

Single sample (SGD):
  + Fastest update per step
  - Very noisy gradient → oscillates, slow convergence
  - Can't leverage GPU parallelism

Mini-batch (32-512 samples):
  + Fits in GPU memory
  + Noisy gradient helps escape local minima
  + GPU parallelism (efficient matrix multiply)
  + Many gradient updates per epoch

Typical batch sizes:
  CNN image: 32-256
  BERT fine-tuning: 16-32 (transformers are memory hungry)
  LLM training: 256-4096 (with gradient accumulation)

Shuffle=True for training (prevents the model from learning sample order)
Shuffle=False for validation (deterministic, no order bias)
"""
print(Q7)


# ── Q8 ────────────────────────────────────────────────────────
print("=" * 60)
print("Q8: Debugging a Model That Isn't Learning")
print("=" * 60)

Q8 = """
Systematic debugging checklist:

1. Check the loss is computing correctly
   print(loss)  → is it NaN? Is it a reasonable starting value?
   CrossEntropy on 10 classes should start near log(10) ≈ 2.3

2. Check gradients are flowing
   for name, p in model.named_parameters():
       if p.grad is not None:
           print(name, p.grad.abs().mean())
   → All near zero? Vanishing gradients. Add residual connections or change activation.
   → All very large? Exploding gradients. Lower lr or clip_grad_norm_().

3. Overfit a tiny batch first (sanity check)
   x, y = next(iter(train_loader))
   for _ in range(1000):
       loss = criterion(model(x), y)
       optimizer.zero_grad(); loss.backward(); optimizer.step()
   → If loss doesn't drop to ~0: bug in model, loss, or data.
   → If it does: model works, problem is generalization.

4. Check data loading
   print(X.shape, y.shape, y.unique())
   print(y[:10])  → are labels correct?
   → Accidentally shuffled X but not y? → random labels → model can't learn.

5. Check for data leakage / wrong split
   Did you fit the scaler on test data? → inflated val accuracy

6. Hyperparameter issues
   lr too high → loss oscillates / NaN / explodes
   lr too low  → barely moves (try 10× larger)
   Start with Adam(lr=1e-3), then tune from there.

7. Architecture issues
   No activation between layers? → linear model (no capacity for non-linearity)
   Applying softmax before CrossEntropyLoss? → log-softmax applied twice

8. Mode bug
   model.eval() during training? Dropout off → memorizes training data
   model.train() during eval? Dropout on → non-deterministic val accuracy

Golden rule: always check that loss decreases on a single batch first.
"""
print(Q8)

# Demonstrate gradient clipping (for exploding gradients)
model = nn.Linear(10, 1)
x = torch.randn(4, 10)
y = torch.randn(4, 1)
optimizer = torch.optim.SGD(model.parameters(), lr=10.0)  # huge lr → exploding

for _ in range(1):
    optimizer.zero_grad()
    loss = ((model(x) - y) ** 2).mean()
    loss.backward()

grad_before = model.weight.grad.norm().item()
torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
grad_after  = model.weight.grad.norm().item()
print(f"Gradient norm before clip: {grad_before:.4f}")
print(f"Gradient norm after  clip: {grad_after:.4f}  (capped at 1.0)")

print("\n" + "─" * 60)
print("All 8 Q&As complete! Key takeaways:")
print("  1. Vanishing grads: ReLU (no squashing) + skip connections (gradient highway)")
print("  2. train()=dropout active; eval()=deterministic + no_grad()=no graph")
print("  3. zero_grad() because PyTorch accumulates — must clear each step")
print("  4. Attention: Q×K^T scores = which tokens attend to which; O(1) path length")
print("  5. Always try transfer learning first; rarely worse, often much better")
print("  6. Parameters=model.state_dict() (learned); hyperparams=your code choices")
print("  7. Mini-batches: memory, GPU parallelism, helpful noise for escaping minima")
print("  8. Debug: overfit one batch first, check gradients, check loss shape")
