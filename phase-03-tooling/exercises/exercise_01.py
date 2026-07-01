# ============================================================
# EXERCISE 1 — Set up a real project with uv
# ============================================================
# This is a TERMINAL exercise — not a Python file to run.
# Follow the steps and answer the verification questions at the bottom.
#
# GOAL: Create a new Python project using uv with proper
#       structure, dependencies, and linting config.
# ============================================================

STEPS = """
STEP 1: Install uv (if not already installed)
─────────────────────────────────────────────
Windows (PowerShell):
  powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

Mac/Linux:
  curl -LsSf https://astral.sh/uv/install.sh | sh

Verify: uv --version


STEP 2: Create a new project
─────────────────────────────────────────────
cd e:\\python_AI\\phase-03-tooling\\exercises
uv init myproject
cd myproject


STEP 3: Add dependencies
─────────────────────────────────────────────
uv add requests pydantic
uv add --dev pytest ruff mypy


STEP 4: Look at what was created
─────────────────────────────────────────────
Open pyproject.toml — compare it to the example in 01_virtual_environments.py
Look at: [project] / dependencies / [dependency-groups]
Note the uv.lock file — this is your lock file (like package-lock.json)


STEP 5: Write a simple module in src/myproject/calculator.py
─────────────────────────────────────────────
Create src/myproject/calculator.py with these functions:
  def add(a: float, b: float) -> float
  def subtract(a: float, b: float) -> float
  def multiply(a: float, b: float) -> float
  def divide(a: float, b: float) -> float  # raises ZeroDivisionError if b == 0


STEP 6: Run ruff
─────────────────────────────────────────────
uv run ruff check src/
uv run ruff format src/

Intentionally break something:
- Add an unused import at the top of calculator.py
- Run ruff again and see it flag it
- Run ruff check --fix to auto-fix


STEP 7: Add mypy config and run it
─────────────────────────────────────────────
Add to pyproject.toml:
  [tool.mypy]
  python_version = "3.12"
  strict = true
  ignore_missing_imports = true

Then run: uv run mypy src/

Intentionally break a type:
  def add(a: float, b: float) -> str:   # wrong return type
      return a + b
Run mypy again — see the error.


STEP 8: Verify everything works
─────────────────────────────────────────────
uv run python -c "from myproject.calculator import add; print(add(1, 2))"
"""

print(STEPS)


# ── Verification Questions ────────────────────────────────────
QUESTIONS = """
After completing the steps, answer these questions:

1. What file did `uv init` create that defines your project?
   Answer: _______

2. What's the difference between `uv add requests` and `uv add --dev pytest`?
   Answer: _______

3. Where are installed packages stored? (hint: not node_modules)
   Answer: _______

4. What does `uv run pytest` do differently from just `pytest`?
   Answer: _______

5. What ruff rule covers unused imports? (hint: run ruff --select ALL and look)
   Answer: F401
"""

print(QUESTIONS)
