"""
Exercise 02 — Dropout and BatchNorm: Observe Their Effect on Overfitting

Train 3 versions of the same network on a small dataset:
  1. Baseline (no regularization)
  2. With Dropout
  3. With Dropout + BatchNorm

Compare train vs val loss curves to see which generalizes best.

Run: python exercise_02.py
All assertions must pass.
"""
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader, random_split
import numpy as np

torch.manual_seed(42)
np.random.seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"


# ── Dataset: small + noisy → easy to overfit ─────────────────
N_TRAIN = 200
N_FEATURES = 50  # many features → easy to memorize with large network

X = torch.randn(N_TRAIN, N_FEATURES)
# Only first 5 features matter → rest is noise (overfitting bait)
true_weights = torch.zeros(N_FEATURES)
true_weights[:5] = torch.tensor([1.5, -2.0, 1.0, -1.5, 0.8])
y = (X @ true_weights + torch.randn(N_TRAIN) * 0.5 > 0).long()

dataset = TensorDataset(X, y)
train_size = 160
val_size   = 40
train_ds, val_ds = random_split(dataset, [train_size, val_size])

train_loader = DataLoader(train_ds, batch_size=16, shuffle=True)
val_loader   = DataLoader(val_ds,   batch_size=40, shuffle=False)


# ── Three model variants ───────────────────────────────────────
class BaselineNet(nn.Module):
    def __init__(self, n_features: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, 256),
            nn.ReLU(),
            nn.Linear(256, 256),
            nn.ReLU(),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Linear(128, 2),
        )
    def forward(self, x): return self.net(x)

class DropoutNet(nn.Module):
    def __init__(self, n_features: int, p: float = 0.5):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, 256),
            nn.ReLU(),
            nn.Dropout(p),            # ← added
            nn.Linear(256, 256),
            nn.ReLU(),
            nn.Dropout(p),            # ← added
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(p / 2),        # ← smaller dropout near output
            nn.Linear(128, 2),
        )
    def forward(self, x): return self.net(x)

class FullRegNet(nn.Module):
    def __init__(self, n_features: int, p: float = 0.4):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, 256),
            nn.BatchNorm1d(256),      # ← normalize activations
            nn.ReLU(),
            nn.Dropout(p),
            nn.Linear(256, 256),
            nn.BatchNorm1d(256),      # ← added
            nn.ReLU(),
            nn.Dropout(p),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),      # ← added
            nn.ReLU(),
            nn.Dropout(p / 2),
            nn.Linear(128, 2),
        )
    def forward(self, x): return self.net(x)


# ── Training function ─────────────────────────────────────────
def train_model(model: nn.Module, n_epochs: int = 50) -> dict:
    model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}

    for epoch in range(n_epochs):
        # Train
        model.train()
        t_loss, t_correct, t_total = 0.0, 0, 0
        for X_batch, y_batch in train_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            optimizer.zero_grad()
            out  = model(X_batch)
            loss = criterion(out, y_batch)
            loss.backward()
            optimizer.step()
            t_loss    += loss.item()
            t_correct += (out.argmax(1) == y_batch).sum().item()
            t_total   += len(y_batch)

        # Validate
        model.eval()
        v_loss, v_correct, v_total = 0.0, 0, 0
        with torch.no_grad():
            for X_batch, y_batch in val_loader:
                X_batch, y_batch = X_batch.to(device), y_batch.to(device)
                out  = model(X_batch)
                loss = criterion(out, y_batch)
                v_loss    += loss.item()
                v_correct += (out.argmax(1) == y_batch).sum().item()
                v_total   += len(y_batch)

        history["train_loss"].append(t_loss / len(train_loader))
        history["val_loss"].append(v_loss / len(val_loader))
        history["train_acc"].append(t_correct / t_total)
        history["val_acc"].append(v_correct / v_total)

    return history


# ── Train all 3 ───────────────────────────────────────────────
print("=" * 60)
print("TRAINING 3 MODEL VARIANTS")
print("=" * 60)

N_EPOCHS = 60
models = {
    "Baseline (no reg)": BaselineNet(N_FEATURES),
    "Dropout":           DropoutNet(N_FEATURES),
    "Dropout + BN":      FullRegNet(N_FEATURES),
}

histories = {}
for name, model in models.items():
    print(f"Training {name}...", end=" ", flush=True)
    histories[name] = train_model(model, n_epochs=N_EPOCHS)
    h = histories[name]
    print(f"train_acc={h['train_acc'][-1]:.3f}  val_acc={h['val_acc'][-1]:.3f}")


# ── Results analysis ──────────────────────────────────────────
print("\n" + "=" * 60)
print("RESULTS COMPARISON")
print("=" * 60)

print(f"\n{'Model':<22} {'Train Acc':>10} {'Val Acc':>9} {'Overfit Gap':>12} {'Train Loss':>11} {'Val Loss':>10}")
print("-" * 78)

gaps = {}
val_accs = {}
for name, h in histories.items():
    train_acc = h["train_acc"][-1]
    val_acc   = h["val_acc"][-1]
    gap       = train_acc - val_acc
    train_loss = h["train_loss"][-1]
    val_loss   = h["val_loss"][-1]
    gaps[name] = gap
    val_accs[name] = val_acc
    print(f"  {name:<20} {train_acc:>10.4f} {val_acc:>9.4f} {gap:>12.4f} {train_loss:>11.4f} {val_loss:>10.4f}")

# Show where overfitting peaks
print("\nOverfitting progression (train - val loss gap at epoch 30 vs 60):")
for name, h in histories.items():
    gap_mid  = h["train_loss"][29] - h["val_loss"][29]
    gap_end  = h["train_loss"][-1] - h["val_loss"][-1]
    trend = "getting worse ↑" if gap_end > gap_mid + 0.05 else "stable ✓"
    print(f"  {name:<22}: epoch 30={gap_mid:+.4f}  epoch 60={gap_end:+.4f}  {trend}")

analysis = """
Expected observations:
  Baseline:       trains to ~99% but val drops significantly (memorizes noise)
  Dropout:        slower training convergence, smaller train-val gap
  Dropout + BN:   best generalization; BN speeds up training, dropout reduces overfitting

Why BatchNorm helps:
  - Normalizes activations → more stable gradients → can use higher lr
  - Acts as a weak regularizer (noise from batch statistics)
  - Reduces sensitivity to weight initialization

Why Dropout helps:
  - Forces network to NOT rely on any single neuron
  - Creates an ensemble of sub-networks → robust features

Important: DISABLE dropout and use running stats (not batch stats) during inference.
  model.eval()  → handles this automatically
"""
print(analysis)


# ── Assertions ────────────────────────────────────────────────
baseline_gap = gaps["Baseline (no reg)"]
dropout_gap  = gaps["Dropout"]
fullreg_gap  = gaps["Dropout + BN"]

assert baseline_gap > 0, "Baseline should show some overfitting (train > val)"
assert dropout_gap <= baseline_gap + 0.05, "Dropout should not increase overfitting gap significantly"
assert fullreg_gap <= baseline_gap + 0.05, "Dropout+BN should not worsen overfitting vs baseline"

# All models should achieve reasonable validation accuracy
for name, h in histories.items():
    best_val = max(h["val_acc"])
    assert best_val >= 0.60, f"{name}: best val accuracy {best_val:.3f} too low (≥0.60 expected)"

# Regularized models should have smaller final overfit gap than baseline
assert dropout_gap <= baseline_gap or val_accs["Dropout"] >= val_accs["Baseline (no reg)"] - 0.05, \
    "Dropout should help (smaller gap or same val accuracy)"

print("\nAll assertions passed! ✓")
print(f"\nBaseline overfit gap:    {baseline_gap:.4f}")
print(f"Dropout overfit gap:     {dropout_gap:.4f}")
print(f"Dropout+BN overfit gap:  {fullreg_gap:.4f}")
