"""
Phase 9 — Lesson 3: The PyTorch Training Loop

The canonical training loop — you'll write this pattern for every model.

Components:
  Dataset + DataLoader — batch loading
  Model (nn.Module)
  Loss function
  Optimizer — updates weights
  Training loop — forward → loss → backward → step
  Validation loop — evaluate without updating

Run: python 03_training_loop.py
"""
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader, TensorDataset, random_split
import numpy as np

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(42)
np.random.seed(42)

print(f"Using device: {device}")


# ── 1. Dataset and DataLoader ─────────────────────────────────
print("\n" + "=" * 60)
print("1. DATASET AND DATALOADER")
print("=" * 60)

dataloader_explanation = """
Dataset: wraps your data and provides __len__ and __getitem__
DataLoader: wraps a Dataset and provides:
  - Batching (splits data into mini-batches)
  - Shuffling (randomizes order each epoch)
  - Parallel loading (num_workers)

Why mini-batches instead of full dataset?
  - Full dataset: one gradient update per epoch, slow, high memory
  - One sample: noisy gradient, slow
  - Mini-batch (32-512): good balance of speed, noise, memory

TensorDataset: wraps tensors directly (simplest Dataset subclass)
Custom Dataset: for complex data loading (files, augmentation, etc.)
"""
print(dataloader_explanation)

# TensorDataset — simplest approach
X = torch.randn(1000, 8)    # 1000 samples, 8 features
y = (X[:, 0] + X[:, 1] > 0).long()  # binary label based on features

dataset = TensorDataset(X, y)
print(f"Dataset size: {len(dataset)}")
print(f"Sample [0]: X.shape={dataset[0][0].shape}, y={dataset[0][1]}")

# Train/val split
train_size = int(0.8 * len(dataset))
val_size   = len(dataset) - train_size
train_ds, val_ds = random_split(dataset, [train_size, val_size])

train_loader = DataLoader(train_ds, batch_size=32, shuffle=True)
val_loader   = DataLoader(val_ds,   batch_size=64, shuffle=False)

print(f"\nTrain: {len(train_ds)} samples → {len(train_loader)} batches of 32")
print(f"Val:   {len(val_ds)} samples → {len(val_loader)} batches of 64")

# Custom Dataset example
class TabularDataset(Dataset):
    """Custom Dataset for tabular data from NumPy arrays."""
    def __init__(self, X: np.ndarray, y: np.ndarray):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self) -> int:
        return len(self.X)

    def __getitem__(self, idx: int):
        return self.X[idx], self.y[idx]

X_np = np.random.randn(100, 4).astype(np.float32)
y_np = (X_np[:, 0] > 0).astype(np.int64)
custom_ds = TabularDataset(X_np, y_np)
print(f"\nCustom Dataset size: {len(custom_ds)}")


# ── 2. Optimizers ─────────────────────────────────────────────
print("\n" + "=" * 60)
print("2. OPTIMIZERS")
print("=" * 60)

optimizer_explanation = """
Optimizers update model weights using gradients.

  optimizer.zero_grad()   # clear gradients from previous step
  loss.backward()         # compute gradients via autograd
  optimizer.step()        # update weights using gradients

Common optimizers:

SGD (Stochastic Gradient Descent):
  w = w - lr × grad
  Simple but slow to converge. Rarely used alone in DL.

SGD with Momentum:
  velocity = momentum × velocity - lr × grad
  w = w + velocity
  Accelerates in consistent gradient directions.

Adam (Adaptive Moment Estimation) — THE DEFAULT CHOICE:
  Adapts learning rate per parameter using past gradients.
  lr = 1e-3 is almost always a good starting point.
  ✅ Fast convergence, works on most problems without tuning

AdamW:
  Adam + weight decay regularization (decoupled from gradients)
  Better generalization than Adam. Use for transformers/LLMs.

RMSprop:
  Like Adam but without first moment. Good for RNNs.

Rule of thumb:
  Start with Adam(lr=1e-3) or AdamW(lr=1e-4)
  If you need max performance: tune lr with a scheduler
"""
print(optimizer_explanation)

model_demo = nn.Linear(8, 2)

sgd  = torch.optim.SGD(model_demo.parameters(), lr=0.01, momentum=0.9)
adam = torch.optim.Adam(model_demo.parameters(), lr=1e-3)
adamw = torch.optim.AdamW(model_demo.parameters(), lr=1e-4, weight_decay=0.01)

print(f"SGD:    {sgd}")
print(f"Adam:   {adam}")
print(f"AdamW:  {adamw}")


# ── 3. Full training loop ─────────────────────────────────────
print("\n" + "=" * 60)
print("3. THE TRAINING LOOP")
print("=" * 60)

# Model
class BinaryClassifier(nn.Module):
    def __init__(self, input_dim: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),         # single output for binary classification
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)   # (batch, 1) → (batch,)

model = BinaryClassifier(input_dim=8).to(device)
criterion = nn.BCEWithLogitsLoss()   # binary classification
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

def accuracy(logits: torch.Tensor, labels: torch.Tensor) -> float:
    preds = (logits > 0).long()   # threshold at 0 (sigmoid(0)=0.5)
    return (preds == labels).float().mean().item()

# Training loop
NUM_EPOCHS = 20
train_history = {"loss": [], "acc": []}
val_history   = {"loss": [], "acc": []}

print(f"Training for {NUM_EPOCHS} epochs...")
print(f"{'Epoch':>6} {'Train Loss':>11} {'Train Acc':>10} {'Val Loss':>10} {'Val Acc':>9}")
print("-" * 52)

for epoch in range(NUM_EPOCHS):
    # ── Training phase ──────────────────────────────
    model.train()
    train_loss = 0.0
    train_acc  = 0.0
    n_batches  = 0

    for X_batch, y_batch in train_loader:
        X_batch = X_batch.to(device)
        y_batch = y_batch.to(device).float()  # BCEWithLogitsLoss needs float

        # ↓ The 4-step training pattern — memorize this
        optimizer.zero_grad()           # 1. clear old gradients
        logits = model(X_batch)         # 2. forward pass
        loss   = criterion(logits, y_batch)  # 3. compute loss
        loss.backward()                 # 4a. compute gradients
        optimizer.step()                # 4b. update weights

        train_loss += loss.item()
        train_acc  += accuracy(logits, y_batch.long())
        n_batches  += 1

    train_loss /= n_batches
    train_acc  /= n_batches

    # ── Validation phase ────────────────────────────
    model.eval()
    val_loss = 0.0
    val_acc  = 0.0
    n_val    = 0

    with torch.no_grad():
        for X_val, y_val in val_loader:
            X_val = X_val.to(device)
            y_val = y_val.to(device).float()
            logits = model(X_val)
            val_loss += criterion(logits, y_val).item()
            val_acc  += accuracy(logits, y_val.long())
            n_val    += 1

    val_loss /= n_val
    val_acc  /= n_val

    train_history["loss"].append(train_loss)
    train_history["acc"].append(train_acc)
    val_history["loss"].append(val_loss)
    val_history["acc"].append(val_acc)

    if (epoch + 1) % 5 == 0 or epoch == 0:
        print(f"{epoch+1:>6}   {train_loss:>10.4f}   {train_acc:>9.4f}   {val_loss:>9.4f}   {val_acc:>8.4f}")

print(f"\nFinal train acc: {train_history['acc'][-1]:.4f}")
print(f"Final val acc:   {val_history['acc'][-1]:.4f}")


# ── 4. Learning rate schedulers ───────────────────────────────
print("\n" + "=" * 60)
print("4. LEARNING RATE SCHEDULERS")
print("=" * 60)

scheduler_explanation = """
Learning rate (lr) is the most important hyperparameter.
  Too high: loss oscillates, doesn't converge
  Too low:  converges slowly, may get stuck

Schedulers: adjust lr during training automatically.

Common schedulers:

StepLR: reduce lr by factor every N epochs
  scheduler = StepLR(optimizer, step_size=10, gamma=0.1)
  → lr × 0.1 every 10 epochs

CosineAnnealingLR: lr follows cosine curve (smooth decay + restart)
  → Very popular, often best default

ReduceLROnPlateau: reduce lr when metric stops improving
  scheduler.step(val_loss)   # call with current metric
  → Good for unknown training dynamics

OneCycleLR: warm up then cool down in one cycle
  → Fast.ai popularized this; great for training quickly

Warmup: gradually increase lr from near-0 at start
  → Standard for Transformers (they're sensitive to early lr)

Usage pattern:
  for epoch in range(epochs):
      train(...)
      scheduler.step()   # update lr after each epoch
      print(optimizer.param_groups[0]['lr'])   # current lr
"""
print(scheduler_explanation)

model2 = nn.Linear(8, 2)
opt    = torch.optim.Adam(model2.parameters(), lr=0.1)
sched  = torch.optim.lr_scheduler.StepLR(opt, step_size=3, gamma=0.5)

print("StepLR demo (step_size=3, gamma=0.5):")
for epoch in range(10):
    sched.step()
    lr = opt.param_groups[0]["lr"]
    print(f"  Epoch {epoch+1:2d}: lr = {lr:.5f}")


# ── 5. Saving and loading models ──────────────────────────────
print("\n" + "=" * 60)
print("5. SAVING AND LOADING MODELS")
print("=" * 60)

save_explanation = """
Two ways to save a PyTorch model:

1. Save just the weights (recommended):
   torch.save(model.state_dict(), "model.pt")

   # Load:
   model = MyModel(...)           # recreate the architecture first!
   model.load_state_dict(torch.load("model.pt", map_location=device))
   model.eval()

2. Save the entire model (not recommended):
   torch.save(model, "model.pt")   # pickles the class definition too
   # Breaks if you rename the class or move the file

Save a checkpoint (to resume training):
   torch.save({
       "epoch": epoch,
       "model_state": model.state_dict(),
       "optimizer_state": optimizer.state_dict(),
       "loss": val_loss,
   }, "checkpoint.pt")

   # Resume:
   ckpt = torch.load("checkpoint.pt")
   model.load_state_dict(ckpt["model_state"])
   optimizer.load_state_dict(ckpt["optimizer_state"])
   start_epoch = ckpt["epoch"] + 1
"""
print(save_explanation)

import os
ckpt_path = "demo_model.pt"
torch.save({
    "epoch": NUM_EPOCHS,
    "model_state": model.state_dict(),
    "optimizer_state": optimizer.state_dict(),
    "train_acc": train_history["acc"][-1],
    "val_acc": val_history["acc"][-1],
}, ckpt_path)
print(f"Checkpoint saved to {ckpt_path}")

# Load and verify
ckpt = torch.load(ckpt_path, map_location=device)
model_loaded = BinaryClassifier(input_dim=8).to(device)
model_loaded.load_state_dict(ckpt["model_state"])
model_loaded.eval()

with torch.no_grad():
    sample = torch.randn(1, 8).to(device)
    orig_out   = model.eval()(sample).item()
    loaded_out = model_loaded(sample).item()
    print(f"Original output: {orig_out:.6f}")
    print(f"Loaded output:   {loaded_out:.6f}  {'✓' if abs(orig_out - loaded_out) < 1e-5 else '✗'}")

os.remove(ckpt_path)
print(f"Cleaned up {ckpt_path}")

print("\nLesson 3 complete — run lesson 4 for CNNs!")
