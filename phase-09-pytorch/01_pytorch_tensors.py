"""
Phase 9 — Lesson 1: PyTorch Tensors

PyTorch tensors are like NumPy arrays, but:
  - Can run on GPU (cuda)
  - Track gradients for automatic differentiation (autograd)

If you know NumPy (Phase 7), you already know 80% of PyTorch tensors.
The new 20%: device placement and gradient tracking.

Install: uv add torch torchvision
         (CPU-only: uv add torch --index-url https://download.pytorch.org/whl/cpu)

Run: python 01_pytorch_tensors.py
"""
import torch
import numpy as np

# ── 1. Creating tensors ───────────────────────────────────────
print("=" * 60)
print("1. CREATING TENSORS")
print("=" * 60)

creation_explanation = """
NumPy → PyTorch mapping:
  np.array([1,2,3])        → torch.tensor([1,2,3])
  np.zeros((3,4))          → torch.zeros(3, 4)
  np.ones((3,4))           → torch.ones(3, 4)
  np.eye(3)                → torch.eye(3)
  np.random.randn(3,4)     → torch.randn(3, 4)
  np.arange(10)            → torch.arange(10)
  np.linspace(0,1,10)      → torch.linspace(0, 1, 10)

Key differences from NumPy:
  - Tensors have a 'dtype' and a 'device' (cpu or cuda)
  - Tensors track gradients (requires_grad=True)
  - NumPy uses float64 by default; PyTorch uses float32 by default
    (float32 is standard in ML — faster on GPU, uses less memory)
"""
print(creation_explanation)

# Basic creation
x = torch.tensor([1.0, 2.0, 3.0, 4.0])
print(f"tensor:  {x}")
print(f"dtype:   {x.dtype}   (float32 — ML standard)")
print(f"shape:   {x.shape}")
print(f"device:  {x.device}")
print(f"ndim:    {x.ndim}")

# Factory functions
zeros  = torch.zeros(2, 3)
ones   = torch.ones(2, 3)
randn  = torch.randn(2, 3)
arange = torch.arange(0, 10, 2)

print(f"\nzeros(2,3):\n{zeros}")
print(f"\nrandn(2,3):\n{randn.round(3)}")
print(f"\narange(0,10,2): {arange}")

# dtype variants
int_t    = torch.zeros(3, dtype=torch.int64)
float_t  = torch.zeros(3, dtype=torch.float32)
bool_t   = torch.zeros(3, dtype=torch.bool)
print(f"\nint64:   {int_t.dtype}")
print(f"float32: {float_t.dtype}  ← use this for ML")
print(f"bool:    {bool_t.dtype}")


# ── 2. NumPy ↔ PyTorch conversion ────────────────────────────
print("\n" + "=" * 60)
print("2. NUMPY ↔ PYTORCH CONVERSION")
print("=" * 60)

conv_explanation = """
torch.from_numpy(arr): NumPy → Tensor (shares memory!)
tensor.numpy():        Tensor → NumPy (shares memory!)

IMPORTANT: They share the same memory buffer.
Modifying one modifies the other (on CPU).
Use .clone() to break the link.
"""
print(conv_explanation)

np_arr = np.array([1.0, 2.0, 3.0], dtype=np.float32)
t = torch.from_numpy(np_arr)

print(f"np_arr: {np_arr}")
print(f"tensor: {t}")

np_arr[0] = 99.0  # modify NumPy
print(f"\nAfter np_arr[0] = 99:")
print(f"np_arr: {np_arr}")
print(f"tensor: {t}  ← ALSO changed (shared memory!)")

t2 = torch.tensor(np_arr)  # COPY (safe)
np_arr[0] = 1.0
print(f"\ntorch.tensor() makes a COPY:")
print(f"np_arr: {np_arr}")
print(f"t2:     {t2}  ← unchanged")


# ── 3. Tensor operations ──────────────────────────────────────
print("\n" + "=" * 60)
print("3. TENSOR OPERATIONS — SAME AS NUMPY")
print("=" * 60)

a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
b = torch.tensor([[5.0, 6.0], [7.0, 8.0]])

# Arithmetic (element-wise)
print(f"a + b:\n{a + b}")
print(f"a * b:\n{a * b}")
print(f"a ** 2:\n{a ** 2}")

# Matrix multiplication (the key operation in neural nets!)
mm = torch.mm(a, b)           # 2D only
matmul = a @ b                 # same as mm for 2D; handles batches too
print(f"\na @ b (matrix multiply):\n{matmul}")

# Reductions
print(f"\na.sum():           {a.sum()}")
print(f"a.mean():          {a.mean()}")
print(f"a.sum(dim=0):      {a.sum(dim=0)}  ← sum along rows (per column)")
print(f"a.sum(dim=1):      {a.sum(dim=1)}  ← sum along cols (per row)")

# Shape manipulation
x = torch.arange(12, dtype=torch.float32)
print(f"\nx:                {x.shape}")
print(f"x.reshape(3,4):   {x.reshape(3,4).shape}")
print(f"x.view(4,3):      {x.view(4,3).shape}")
print(f"x.unsqueeze(0):   {x.unsqueeze(0).shape}  ← adds dim at 0")
print(f"x.unsqueeze(1):   {x.unsqueeze(1).shape}  ← adds dim at 1")

# In neural nets: (batch_size,) → (batch_size, 1) is common
batch = torch.randn(32)       # 32 predictions
batch_col = batch.unsqueeze(1)  # (32, 1) for loss functions
print(f"\nbatch:     {batch.shape}  → {batch_col.shape}")


# ── 4. Device placement — CPU vs GPU ─────────────────────────
print("\n" + "=" * 60)
print("4. DEVICE PLACEMENT — CPU vs GPU")
print("=" * 60)

device_explanation = """
GPU (CUDA) runs matrix operations 10-100× faster than CPU.
  - Modern AI requires GPU for large models
  - MPS (Apple Silicon M-series) also available

Check device availability:
  torch.cuda.is_available()    # NVIDIA GPU
  torch.backends.mps.is_available()  # Apple M-series

Moving tensors between devices:
  t_gpu = t.to("cuda")    or  t.cuda()
  t_cpu = t.to("cpu")     or  t.cpu()

RULE: both operands must be on the SAME device.
  a (cuda) + b (cpu) → RuntimeError!

Standard pattern in training code:
  device = "cuda" if torch.cuda.is_available() else "cpu"
  model.to(device)
  batch = batch.to(device)
"""
print(device_explanation)

cuda_available = torch.cuda.is_available()
mps_available  = torch.backends.mps.is_available()
device = "cuda" if cuda_available else ("mps" if mps_available else "cpu")

print(f"CUDA available: {cuda_available}")
print(f"MPS available:  {mps_available}")
print(f"Using device:   {device}")

t = torch.randn(3, 3)
t_device = t.to(device)
print(f"\nTensor device: {t_device.device}")

# Result is on same device as input
result = t_device @ t_device
print(f"Result device: {result.device}")


# ── 5. Autograd — automatic differentiation ──────────────────
print("\n" + "=" * 60)
print("5. AUTOGRAD — TRACKING GRADIENTS")
print("=" * 60)

autograd_explanation = """
This is the HEART of deep learning. PyTorch tracks every operation
on tensors that have requires_grad=True, building a computation graph.
When you call .backward(), it computes all gradients automatically.

This is what enables gradient descent without you writing dL/dw manually.

Analogy:
  Normal computation: 2 + 3 = 5
  With autograd:      PyTorch also remembers "this 5 came from x+y"
                      so it can compute d(5)/dx = 1 and d(5)/dy = 1

.grad attribute: the gradient dL/d(this tensor)
.backward():     trigger gradient computation for the whole graph
.detach():       create a tensor that doesn't track gradients
torch.no_grad(): context manager — no gradient tracking (use for inference)
"""
print(autograd_explanation)

# Simple example: f(x) = x² + 2x + 1, df/dx = 2x + 2
x = torch.tensor(3.0, requires_grad=True)
y = x ** 2 + 2 * x + 1   # y = 16 when x=3

print(f"x = {x}")
print(f"y = x² + 2x + 1 = {y}")

y.backward()  # compute dy/dx
print(f"dy/dx at x=3: {x.grad}  (expected: 2×3+2 = 8)")
assert abs(x.grad.item() - 8.0) < 1e-5

# Multi-variable: f(x,y) = x²y, df/dx = 2xy, df/dy = x²
x = torch.tensor(2.0, requires_grad=True)
y = torch.tensor(3.0, requires_grad=True)
z = x ** 2 * y

z.backward()
print(f"\nz = x²y, x=2, y=3: z={z.item()}")
print(f"dz/dx = 2xy = {x.grad.item()}  (expected: 2×2×3=12)")
print(f"dz/dy = x²  = {y.grad.item()}   (expected: 4)")

# No-grad for inference
with torch.no_grad():
    y_inf = x ** 2 + 1
    print(f"\nIn no_grad: y_inf.requires_grad = {y_inf.requires_grad}")

# Gradient accumulation WARNING
x = torch.tensor(1.0, requires_grad=True)
for i in range(3):
    loss = x * 2
    loss.backward()
    print(f"  After backward #{i+1}: x.grad = {x.grad}")   # accumulates!
print("  ← Gradients ACCUMULATE! Zero them before each backward:")
print("  optimizer.zero_grad()  OR  x.grad.zero_()")

print("\nLesson 1 complete — run lesson 2 for neural networks!")
