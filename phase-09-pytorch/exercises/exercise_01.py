"""
Exercise 01 — Backpropagation From Scratch

Implement gradient descent for a tiny 2-layer network WITHOUT
using PyTorch's autograd. Compute all gradients by hand using
the chain rule, then verify your implementation matches PyTorch.

Understanding backprop manually is the most important exercise
in this phase — it's what optimizer.step() does under the hood.

Run: python exercise_01.py
All assertions must pass.
"""
import numpy as np
import torch
import torch.nn as nn

np.random.seed(42)
torch.manual_seed(42)

# ── Problem setup ─────────────────────────────────────────────
# 2-layer network: x(3) → [W1(3×4), b1(4)] → ReLU → [W2(4×1), b2] → output
# Loss: MSE = (y - ŷ)²
# We'll do ONE step of gradient descent and verify with PyTorch.

# ── Part 1: NumPy manual backprop ────────────────────────────
print("=" * 60)
print("PART 1: MANUAL BACKPROPAGATION (NumPy)")
print("=" * 60)

# Network weights
W1 = np.array([[0.1, 0.2, -0.3, 0.4],
               [0.5, -0.1, 0.2, 0.1],
               [-0.2, 0.3, 0.1, -0.4]], dtype=np.float64)  # (3, 4)
b1 = np.zeros(4, dtype=np.float64)

W2 = np.array([[0.2], [-0.1], [0.3], [0.1]], dtype=np.float64)  # (4, 1)
b2 = np.zeros(1, dtype=np.float64)

# Single training sample
x = np.array([[1.0, -0.5, 0.8]], dtype=np.float64)  # (1, 3)
y = np.array([[1.0]], dtype=np.float64)               # (1, 1)

lr = 0.1

# ── Forward pass ─────────────────────────────────────────────
z1 = x @ W1 + b1            # (1, 4): pre-activation of hidden layer
a1 = np.maximum(0, z1)      # (1, 4): ReLU activation
z2 = a1 @ W2 + b2           # (1, 1): output logit
y_hat = z2                  # no final activation (regression)

loss = 0.5 * np.mean((y - y_hat) ** 2)   # MSE (0.5 for cleaner gradient)

print(f"Forward pass:")
print(f"  z1 = {z1.round(4)}")
print(f"  a1 = ReLU(z1) = {a1.round(4)}")
print(f"  ŷ  = {y_hat.round(4)}")
print(f"  loss = {loss:.6f}")

# ── Backward pass (chain rule) ────────────────────────────────
# d(loss)/d(ŷ) = -(y - ŷ) / n = (ŷ - y)
dL_dz2 = (y_hat - y)            # (1, 1): dLoss/dz2

# Layer 2 gradients
dL_dW2 = a1.T @ dL_dz2          # (4, 1): dLoss/dW2
dL_db2 = dL_dz2.sum(axis=0)     # (1,)
dL_da1 = dL_dz2 @ W2.T          # (1, 4): dLoss/da1

# ReLU gradient: pass through where z1 > 0, zero otherwise
dL_dz1 = dL_da1 * (z1 > 0).astype(float)  # (1, 4)

# Layer 1 gradients
dL_dW1 = x.T @ dL_dz1           # (3, 4): dLoss/dW1
dL_db1 = dL_dz1.sum(axis=0)     # (4,)

print(f"\nGradients (manual):")
print(f"  dL/dW2 = {dL_dW2.T.round(6)}")
print(f"  dL/db2 = {dL_db2.round(6)}")
print(f"  dL/dW1 (first row) = {dL_dW1[0].round(6)}")

# ── Gradient descent step ─────────────────────────────────────
W1_new = W1 - lr * dL_dW1
b1_new = b1 - lr * dL_db1
W2_new = W2 - lr * dL_dW2
b2_new = b2 - lr * dL_db2


# ── Part 2: Verify with PyTorch autograd ─────────────────────
print("\n" + "=" * 60)
print("PART 2: VERIFY WITH PYTORCH AUTOGRAD")
print("=" * 60)

# Create the SAME weights as tensors with grad tracking
W1_t = torch.tensor(W1, dtype=torch.float64, requires_grad=True)
b1_t = torch.tensor(b1, dtype=torch.float64, requires_grad=True)
W2_t = torch.tensor(W2, dtype=torch.float64, requires_grad=True)
b2_t = torch.tensor(b2, dtype=torch.float64, requires_grad=True)

x_t = torch.tensor(x, dtype=torch.float64)
y_t = torch.tensor(y, dtype=torch.float64)

# Forward pass (identical operations)
z1_t   = x_t @ W1_t + b1_t
a1_t   = torch.relu(z1_t)
z2_t   = a1_t @ W2_t + b2_t
loss_t = 0.5 * torch.mean((y_t - z2_t) ** 2)

# Backward pass (autograd)
loss_t.backward()

print("Comparing manual vs PyTorch gradients:")
print(f"\n  dL/dW2:")
print(f"    Manual:  {dL_dW2.T.round(8)}")
print(f"    PyTorch: {W2_t.grad.T.numpy().round(8)}")

print(f"\n  dL/dW1 (first row):")
print(f"    Manual:  {dL_dW1[0].round(8)}")
print(f"    PyTorch: {W1_t.grad[0].numpy().round(8)}")

# ── Part 3: Verify updated weights ───────────────────────────
print("\n" + "=" * 60)
print("PART 3: GRADIENT DESCENT STEP")
print("=" * 60)

optimizer = torch.optim.SGD([W1_t, b1_t, W2_t, b2_t], lr=lr)

# Zero grad and step (replays what we did manually)
W1_t = torch.tensor(W1, dtype=torch.float64, requires_grad=True)
b1_t = torch.tensor(b1, dtype=torch.float64, requires_grad=True)
W2_t = torch.tensor(W2, dtype=torch.float64, requires_grad=True)
b2_t = torch.tensor(b2, dtype=torch.float64, requires_grad=True)
optimizer = torch.optim.SGD([W1_t, b1_t, W2_t, b2_t], lr=lr)

optimizer.zero_grad()
z1_t = x_t @ W1_t + b1_t
a1_t = torch.relu(z1_t)
z2_t = a1_t @ W2_t + b2_t
loss_t = 0.5 * torch.mean((y_t - z2_t) ** 2)
loss_t.backward()
optimizer.step()

print("Updated weights (manual vs PyTorch):")
print(f"  W2 manual: {W2_new.T.round(8)}")
print(f"  W2 torch:  {W2_t.data.T.numpy().round(8)}")
print(f"  W1[0] manual: {W1_new[0].round(8)}")
print(f"  W1[0] torch:  {W1_t.data[0].numpy().round(8)}")

# ── Assertions ────────────────────────────────────────────────
tol = 1e-6

# Gradient check
grad_W2_diff = np.abs(dL_dW2 - W2_t.grad.numpy())
assert grad_W2_diff.max() < tol, f"W2 gradients differ: max diff={grad_W2_diff.max()}"

grad_W1_diff = np.abs(dL_dW1 - W1_t.grad.numpy())
assert grad_W1_diff.max() < tol, f"W1 gradients differ: max diff={grad_W1_diff.max()}"

grad_b1_diff = np.abs(dL_db1 - b1_t.grad.numpy())
assert grad_b1_diff.max() < tol, f"b1 gradients differ: max diff={grad_b1_diff.max()}"

# Weight update check
W2_torch_updated = W2_t.data.numpy()
assert np.abs(W2_new - W2_torch_updated).max() < tol, "W2 updates differ"

W1_torch_updated = W1_t.data.numpy()
assert np.abs(W1_new - W1_torch_updated).max() < tol, "W1 updates differ"

# Loss should decrease after one step
z1_new = x @ W1_new + b1_new
a1_new = np.maximum(0, z1_new)
y_hat_new = a1_new @ W2_new + b2_new
loss_new = 0.5 * np.mean((y - y_hat_new) ** 2)
assert loss_new < loss, f"Loss should decrease after gradient step: {loss:.6f} → {loss_new:.6f}"

print(f"\nLoss decreased: {loss:.6f} → {loss_new:.6f}  ✓")
print("\nAll assertions passed! ✓")
print("\nKey insight: optimizer.step() does EXACTLY what you computed above.")
print("PyTorch autograd just computes the chain rule so you don't have to.")
