# Python Learning Roadmap: Beginner to AI Engineer
**Tailored for a Node.js developer targeting AI Engineering & Backend APIs**

---

## Context

You are an experienced Node.js web developer who understands programming fundamentals. This roadmap skips generic programming explanations and instead focuses on what makes Python different from JavaScript, what Python-specific idioms you need to master, and how to build toward your primary goal: becoming an AI Engineer who can build AI applications, APIs, and production-ready systems.

The roadmap is organized into **10 phases** with a practical project at the end of each phase. Each phase should be completed before moving to the next. Estimated duration: ~5-6 months at a comfortable pace (1-2 hours/day).

---

## Phase 1 — Python Syntax & Core Differences from JavaScript
**Goal:** Be fluent in Python syntax. Write your first real script.

### What to Learn
- **Environment Setup**
  - Install Python 3.12+ via `pyenv` (like `nvm` for Python)
  - Install `uv` (the modern, fast package manager — think `pnpm` for Python)
  - VS Code with Pylance extension + Python extension
  - The REPL (`python3`) — your best friend for experimentation

- **Syntax Differences from JS** (the critical ones)
  - Indentation instead of `{}` — Python uses whitespace as structure
  - `None` vs `null`, `True/False` vs `true/false`
  - `print()` is a function (not a keyword like in old Python)
  - No `let/const/var` — just assign: `x = 5`
  - String formatting: f-strings `f"Hello {name}"` (like JS template literals)
  - `//` is integer division, not a comment — comments use `#`
  - Equality: `==` works; `===` doesn't exist (Python is strongly typed, no coercion)

- **Data Types**
  - `int`, `float`, `str`, `bool`, `None`
  - `type()` and `isinstance()` — runtime type inspection
  - Type coercion: Python doesn't auto-coerce like JS (`"5" + 5` is a TypeError)

- **Core Collections** (Python's equivalents to JS arrays/objects)
  | Python | JavaScript |
  |--------|-----------|
  | `list` | `Array` |
  | `dict` | `Object` / `Map` |
  | `tuple` | (no direct equiv — immutable array) |
  | `set` | `Set` |
  
  Key list methods: `append()`, `extend()`, `pop()`, `remove()`, slicing `[1:3]`, negative indexing `[-1]`
  Key dict methods: `.get()`, `.items()`, `.keys()`, `.values()`, `.update()`

- **Control Flow**
  - `if / elif / else` (not `else if`)
  - `for item in collection:` — Python's for-of equivalent
  - `for i, item in enumerate(items):` — when you need the index
  - `for key, value in dict.items():` — destructured dict iteration
  - `while` loops, `break`, `continue`
  - No `switch` — use `match` (Python 3.10+, like JS switch with pattern matching)

- **Functions**
  - `def my_func(a, b):` — `return` works the same
  - Default arguments: `def greet(name, greeting="Hello"):` 
  - Keyword arguments (call-site): `greet(greeting="Hi", name="Alice")`
  - `*args` = rest params `...args`; `**kwargs` = options object `{...opts}`
  - No function hoisting — define before calling
  - `lambda x: x * 2` — arrow functions equivalent (but more limited in Python)

- **String Operations**
  - f-strings, `.format()`, `.strip()`, `.split()`, `.join()`, `.replace()`
  - Multiline strings with `"""triple quotes"""`
  - String is immutable — same as JS

- **Basic I/O & File Operations**
  - `input()` for user input (always returns string)
  - `open()`, `read()`, `write()` — file handling
  - `with open("file.txt") as f:` — the Pythonic way (auto-closes)
  - JSON: `import json; json.loads()` / `json.dumps()` (same concept as `JSON.parse/stringify`)

### Project
**CLI Budget Tracker** — A command-line tool that reads/writes transactions to a JSON file, calculates totals, filters by category. Use functions, file I/O, dicts, lists.

### Exercises
1. Write a function that takes a list of numbers and returns a dict with `{min, max, avg, sum}` — without using `min()`, `max()`, `sum()` built-ins.
2. Build a simple word frequency counter: read a string, return a dict of `{word: count}` sorted by frequency.
3. Parse a CSV string (no library) into a list of dicts.

### Interview Questions for This Phase
- What's the difference between a list and a tuple in Python?
- How does Python handle type coercion compared to JavaScript?
- What happens when you do `a = [1,2,3]; b = a; b.append(4)` — what is `a`? Why?
- What's the difference between `==` and `is` in Python?

---

## Phase 2 — Pythonic Code & Advanced Language Features
**Goal:** Write code that looks and feels native to Python, not "JS translated to Python."

### What to Learn
- **List / Dict / Set Comprehensions** — Python's killer feature
  ```python
  # Instead of:
  result = []
  for x in numbers:
      if x > 0:
          result.append(x * 2)
  # Write:
  result = [x * 2 for x in numbers if x > 0]
  
  # Dict comprehension:
  word_lengths = {word: len(word) for word in words}
  
  # Set comprehension:
  unique_domains = {email.split("@")[1] for email in emails}
  ```

- **Generators & Iterators**
  - `yield` — creates a generator (lazy evaluation, memory-efficient)
  - Generator expressions: `(x*2 for x in range(1000000))` — doesn't load all into memory
  - `next()`, `iter()` — how iteration protocol works under the hood
  - Why this matters for AI/data: processing huge datasets without OOM errors

- **Decorators** — Python's most powerful meta-programming feature
  ```python
  def timer(func):
      def wrapper(*args, **kwargs):
          start = time.time()
          result = func(*args, **kwargs)
          print(f"Took {time.time() - start:.2f}s")
          return result
      return wrapper
  
  @timer
  def slow_function(): ...
  ```
  - Understand `functools.wraps` — preserves function metadata
  - Built-in decorators: `@property`, `@staticmethod`, `@classmethod`
  - FastAPI uses decorators heavily (`@app.get("/")`) — you'll use these constantly

- **Context Managers** — the `with` statement
  ```python
  with open("file.txt") as f:
      data = f.read()  # auto-closes even on exception
  
  # Create your own with __enter__ / __exit__
  # Or use contextlib.contextmanager decorator
  ```

- **Object-Oriented Python**
  - `class`, `__init__(self, ...)` — `self` is `this` but explicit always
  - Inheritance: `class Dog(Animal):`
  - `super().__init__()`
  - Dunder (magic) methods: `__str__`, `__repr__`, `__len__`, `__eq__`, `__add__`
  - `@dataclass` — Python 3.7+ way to write simple data classes (like TypeScript interfaces with defaults)
  - Abstract classes with `abc.ABC`

- **Type Hints** — Python's TypeScript equivalent (optional but professional)
  ```python
  def greet(name: str, age: int) -> str:
      return f"Hello {name}, you are {age}"
  
  from typing import Optional, List, Dict, Union, Callable
  # Python 3.10+: use `str | None` instead of `Optional[str]`
  ```
  - Type hints are NOT enforced at runtime — they're for tools (Pylance, mypy)
  - `mypy` for static type checking (like running `tsc` in TypeScript)

- **Error Handling**
  - `try / except / else / finally` (vs JS `try/catch/finally`)
  - `except ValueError as e:` — catching specific exceptions
  - `raise ValueError("message")` — throwing exceptions
  - Custom exceptions: `class MyError(Exception):`
  - Python exceptions are classes — not just strings

- **Modules & Imports**
  ```python
  import os
  import os.path
  from os import path
  from os.path import join, exists
  from . import utils        # relative import
  from ..models import User  # parent package import
  ```
  - `if __name__ == "__main__":` — entry point guard (like Node's module.exports check)

### Project
**URL Shortener Library** — A Python package (not an API yet) that shortens URLs using a hash, stores them in-memory with a dict, tracks click counts, and expires links. Use OOP, decorators for logging, type hints throughout, custom exceptions.

### Exercises
1. Rewrite a `for` loop-based data transformation using a single comprehension.
2. Write a decorator `@retry(times=3, delay=1)` that retries a function on exception.
3. Implement a class `InfiniteCounter` that uses `__iter__` and `__next__` to count forever.
4. Write a context manager `@contextmanager` that measures and prints execution time.

### Interview Questions
- What's the difference between `__str__` and `__repr__`?
- When would you use a generator instead of a list? Give a real use case.
- What does `functools.wraps` do, and why is it important?
- Explain Python's MRO (Method Resolution Order) in multiple inheritance.

---

## Phase 3 — Tooling, Testing & Professional Project Structure
**Goal:** Set up a Python project the professional way and write tests.

### What to Learn
- **Virtual Environments & Package Management**
  - `venv`: `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
  - `uv` — the modern fast alternative to `pip` + `venv` combined
    - `uv init myproject` → creates project structure
    - `uv add fastapi` → installs + adds to `pyproject.toml`
    - `uv run python main.py` → runs in the venv automatically
  - `pyproject.toml` — Python's `package.json` equivalent (modern)
  - `requirements.txt` — older, still common in legacy/data science projects

- **Professional Project Structure**
  ```
  my-project/
  ├── src/
  │   └── myapp/
  │       ├── __init__.py
  │       ├── main.py
  │       ├── models/
  │       ├── services/
  │       └── utils/
  ├── tests/
  │   ├── __init__.py
  │   ├── test_models.py
  │   └── test_services.py
  ├── pyproject.toml
  ├── .env
  └── README.md
  ```

- **Testing with pytest**
  - `pytest` is the standard (like Jest for Python)
  - Test files: `test_*.py` or `*_test.py`
  - Test functions: `def test_something():`
  - Assertions: just use `assert` (pytest rewrites them for better error messages)
  - Fixtures: `@pytest.fixture` — like `beforeEach` but more powerful (dependency injection)
  - Parametrize: `@pytest.mark.parametrize("input,expected", [...])` — data-driven tests
  - Mocking: `unittest.mock.patch` or `pytest-mock`'s `mocker` fixture
  - `pytest-asyncio` for testing async code

- **Code Quality Tools**
  - `ruff` — ultra-fast linter + formatter (replaces `flake8`, `isort`, `black` all-in-one)
  - `mypy` — static type checker
  - `pre-commit` hooks — run linting before every commit
  - Configure in `pyproject.toml`

- **Environment Variables**
  - `python-dotenv` — loads `.env` file (same as in Node.js)
  - `pydantic-settings` — strongly typed config from env vars (use this for FastAPI projects)

- **Debugging**
  - `pdb` — Python's built-in debugger (`breakpoint()` in Python 3.7+)
  - VS Code debugger (launch.json)
  - `logging` module — Python's built-in structured logging (vs `console.log`)
  - `loguru` — more ergonomic logging library

### Project
**Refactor Phase 2 URL Shortener** — Restructure it as a proper Python package with `pyproject.toml`, write a full pytest test suite (unit tests + fixtures), add type hints, configure `ruff`, and add logging.

### Exercises
1. Set up a project with `uv`, add `ruff`, configure it in `pyproject.toml`, fix all linting issues.
2. Write parametrized tests for an `is_valid_email()` function — at least 10 test cases.
3. Write a pytest fixture that creates and tears down a temporary SQLite database.

### Interview Questions
- What's the difference between `requirements.txt` and `pyproject.toml`?
- How do pytest fixtures work? How is scope controlled (`function`, `module`, `session`)?
- What is `__init__.py` and when can you omit it (Python 3.3+ namespace packages)?
- How would you mock an external API call in a pytest test?

---

## Phase 4 — Async Python (asyncio)
**Goal:** Understand Python's async model — compare carefully with Node.js since it's similar but different in important ways.

### What to Learn
- **Node.js vs Python Async — Key Differences**
  | Aspect | Node.js | Python asyncio |
  |--------|---------|---------------|
  | Event loop | Always on (runtime) | Explicit, you run it |
  | Async default | Yes (callbacks → Promises → async/await) | No — synchronous by default |
  | Entry point | Any file | `asyncio.run(main())` |
  | Threads | Single-threaded (I/O via libuv) | Single-threaded event loop + threads/processes |
  | GIL | N/A | Exists — affects CPU tasks |

- **Core asyncio Concepts**
  ```python
  import asyncio
  
  async def fetch_data(url: str) -> dict:
      await asyncio.sleep(1)  # simulate I/O
      return {"data": "..."}
  
  async def main():
      # Sequential (awaits each one):
      result1 = await fetch_data("url1")
      result2 = await fetch_data("url2")
      
      # Concurrent (like Promise.all):
      result1, result2 = await asyncio.gather(
          fetch_data("url1"),
          fetch_data("url2")
      )
  
  asyncio.run(main())
  ```
  - `asyncio.gather()` = `Promise.all()`
  - `asyncio.create_task()` = spawning a task in the background
  - `asyncio.wait_for()` = `Promise.race()` with timeout

- **The GIL (Global Interpreter Lock)**
  - Python's biggest gotcha coming from Node.js
  - `asyncio` = concurrent I/O (one thread, event loop) — same as Node
  - `threading` = multiple threads, but GIL prevents true parallel CPU execution
  - `multiprocessing` = multiple processes, bypasses GIL — for CPU-bound work
  - `concurrent.futures` — high-level API for both threads and processes
  - Rule of thumb: I/O-bound → asyncio; CPU-bound → multiprocessing

- **Practical Async Tools**
  - `aiohttp` — async HTTP client (like `fetch` in Node.js)
  - `httpx` — modern HTTP client with both sync and async APIs (recommended)
  - `asyncpg` — async PostgreSQL driver
  - `aiofiles` — async file I/O

- **async generators & context managers**
  ```python
  async def stream_data():
      async for chunk in some_stream:
          yield chunk
  
  async with aiohttp.ClientSession() as session:
      async with session.get(url) as response:
          data = await response.json()
  ```

### Project
**Async Web Scraper / API Aggregator** — Fetch data from 5 public APIs concurrently using `httpx` + `asyncio.gather()`, process/merge the results, and write to a JSON file. Measure the time difference between sequential vs concurrent fetching.

### Exercises
1. Implement `asyncio.gather()` vs sequential `await` and compare timing for 10 concurrent tasks.
2. Write an async function with a timeout using `asyncio.wait_for()`.
3. Build an async rate limiter using `asyncio.Semaphore()` that limits to 5 concurrent requests.

### Interview Questions
- What is the GIL and how does it affect concurrency in Python?
- When would you use `asyncio` vs `threading` vs `multiprocessing`?
- What does `await` actually do — what is it waiting for?
- What is the difference between `asyncio.gather()` and `asyncio.create_task()`?

---

## Phase 5 — FastAPI for REST APIs
**Goal:** Build production-quality REST APIs with FastAPI — this is your Node.js/Express home in Python.

### What to Learn
- **FastAPI vs Express.js Comparison**
  | Feature | Express.js | FastAPI |
  |---------|-----------|---------|
  | Routing | `app.get("/")` | `@app.get("/")` |
  | Middleware | `app.use(fn)` | `app.middleware("http")` or dependencies |
  | Validation | zod/joi manually | Pydantic (automatic) |
  | Async | Default | `async def` or `def` |
  | Docs | swagger-ui (manual) | Auto-generated (OpenAPI) |
  | TypeScript-like | TypeScript | Python type hints + Pydantic |

- **Pydantic Models** — the killer feature
  ```python
  from pydantic import BaseModel, EmailStr, validator
  
  class UserCreate(BaseModel):
      name: str
      email: EmailStr
      age: int
      
      @validator("age")
      def age_must_be_positive(cls, v):
          if v < 0:
              raise ValueError("age must be positive")
          return v
  
  # Automatic validation, serialization, docs generation
  ```

- **FastAPI Core**
  - Path parameters, query parameters, request body
  - Response models (`response_model=UserOut`)
  - Status codes (`status_code=201`)
  - `HTTPException` for error responses
  - Background tasks
  - Static files + templates (Jinja2)

- **Dependency Injection** — FastAPI's superpower
  ```python
  def get_db():
      db = SessionLocal()
      try:
          yield db
      finally:
          db.close()
  
  @app.get("/users")
  def list_users(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
      ...
  ```
  - `Depends()` = testable, composable middleware — more powerful than Express middleware

- **Authentication**
  - OAuth2 with Password flow (JWT)
  - `python-jose` for JWT tokens
  - `passlib` for password hashing (bcrypt)
  - Reusable auth dependency

- **Routers** — like Express Router
  ```python
  router = APIRouter(prefix="/users", tags=["users"])
  ```

- **CORS, Middleware**
  ```python
  app.add_middleware(CORSMiddleware, allow_origins=["*"])
  ```

- **Lifespan Events**
  ```python
  @asynccontextmanager
  async def lifespan(app: FastAPI):
      # startup: connect to DB, load models
      yield
      # shutdown: cleanup
  ```

- **Flask Comparison** (when you encounter it)
  - Flask is older, synchronous by default, more manual (like Express without TypeScript)
  - FastAPI is modern, async-first, auto-validation, auto-docs — always prefer FastAPI for new projects

### Project
**Task Management REST API** — Full CRUD API: users, projects, tasks. JWT auth, Pydantic validation, router separation, dependency injection, automated tests with `pytest` + `TestClient`. Deploy locally with `uvicorn`.

### Exercises
1. Add pagination (`skip`, `limit`) to a list endpoint as query parameters with default values.
2. Implement a `@require_role("admin")` dependency that checks JWT claims.
3. Add request/response logging middleware that logs method, path, status, and duration.

### Interview Questions
- How does FastAPI's dependency injection differ from Express middleware?
- What is Pydantic and why does FastAPI use it?
- What is the difference between `def` and `async def` route handlers in FastAPI?
- How does FastAPI auto-generate OpenAPI documentation?
- When would you choose Flask over FastAPI?

---

## Phase 6 — Databases with Python
**Goal:** Connect your FastAPI APIs to real databases using Python's database ecosystem.

### What to Learn
- **SQLAlchemy** — Python's most popular ORM (like Sequelize/Prisma for Python)
  - Core (raw SQL-ish) vs ORM (models)
  - Declarative models:
    ```python
    class User(Base):
        __tablename__ = "users"
        id: Mapped[int] = mapped_column(primary_key=True)
        email: Mapped[str] = mapped_column(unique=True)
        name: Mapped[str]
    ```
  - Relationships: `relationship()`, `ForeignKey`
  - Sessions: `Session`, `AsyncSession`
  - Queries: `.filter()`, `.where()`, `.join()`, `.limit()`, `.offset()`

- **Alembic** — database migrations (like Prisma Migrate or Sequelize migrations)
  - `alembic init`, `alembic revision --autogenerate`, `alembic upgrade head`

- **Database Drivers**
  - PostgreSQL: `psycopg3` (sync), `asyncpg` (async)
  - SQLite: built-in `sqlite3` (great for dev/testing)
  - MySQL: `pymysql` or `mysqlclient`

- **FastAPI + SQLAlchemy Integration**
  - Async SQLAlchemy with `AsyncSession`
  - DB session as a FastAPI dependency
  - Pydantic models for request/response, SQLAlchemy models for DB

- **Redis with Python**
  - `redis-py` or `aioredis`
  - Caching, session storage, rate limiting, pub/sub
  - Same concepts as in Node.js — just different client library

- **MongoDB with Python**
  - `pymongo` (sync) or `motor` (async)
  - `beanie` — async ODM for MongoDB (like Mongoose for Python/FastAPI)

- **Raw SQL when needed**
  - `databases` library for async raw SQL
  - `psycopg3` directly when ORM is overkill

### Project
**Full-Stack Task API** — Extend Phase 5 project with PostgreSQL via SQLAlchemy (async), Alembic migrations, Redis caching for frequently read data, and a proper dev setup with Docker Compose running Postgres + Redis.

### Exercises
1. Write a SQLAlchemy query with a join, filter, and pagination.
2. Implement a Redis-based cache decorator for a FastAPI endpoint.
3. Write an Alembic migration that adds a column and backfills data.

### Interview Questions
- What is the N+1 query problem and how does SQLAlchemy help avoid it?
- What's the difference between SQLAlchemy Core and ORM?
- How do you handle database connection pooling in FastAPI?
- When would you choose MongoDB over PostgreSQL?

---

## Phase 7 — Data Processing: NumPy & Pandas
**Goal:** Learn the data manipulation tools that underpin all AI/ML work in Python.

### What to Learn
- **NumPy** — N-dimensional arrays, the foundation of numerical computing
  ```python
  import numpy as np
  
  a = np.array([1, 2, 3, 4, 5])
  a * 2          # [2, 4, 6, 8, 10] — vectorized, no loop needed
  a[a > 2]       # [3, 4, 5] — boolean indexing
  a.reshape(5,1) # shape manipulation
  np.dot(a, b)   # matrix multiplication
  ```
  - Broadcasting — operating on arrays of different shapes
  - Linear algebra: `np.linalg`
  - Random: `np.random`
  - Why: PyTorch/TensorFlow tensors have the same API as NumPy arrays

- **Pandas** — tabular data manipulation (like spreadsheets, but in code)
  ```python
  import pandas as pd
  
  df = pd.read_csv("data.csv")
  df.head(), df.info(), df.describe()   # exploration
  df["column"].value_counts()           # frequency
  df[df["age"] > 25]                    # filtering
  df.groupby("category").mean()         # aggregation
  df.merge(other_df, on="id")           # JOIN
  df.pivot_table(...)                   # pivot
  ```
  - `Series` (1D) vs `DataFrame` (2D)
  - Handling missing data: `dropna()`, `fillna()`
  - Apply functions: `df["col"].apply(fn)`, `df.applymap(fn)`
  - `pd.read_csv`, `pd.read_json`, `pd.read_excel`, `to_csv()`
  - Time series: `pd.to_datetime()`, `.resample()`

- **Data Visualization (basics)**
  - `matplotlib` — low-level plotting
  - `seaborn` — statistical plots on top of matplotlib
  - `plotly` — interactive charts (great for notebooks)
  - Jupyter notebooks: `uv add jupyter`, `jupyter lab`

### Project
**Data Analysis Report** — Download a real dataset (e.g., from Kaggle). Use Pandas to clean it, handle missing values, compute statistics, find insights. Produce a Jupyter notebook with charts and a written summary of findings.

### Exercises
1. Implement a moving average using NumPy (no Pandas).
2. Join two DataFrames, handle missing values, compute a derived column.
3. Find the top 10 most common values in a column after normalizing/cleaning strings.

### Interview Questions
- What's the difference between `loc` and `iloc` in Pandas?
- What is vectorization and why is NumPy faster than a Python loop?
- How would you handle a DataFrame with 100M rows that doesn't fit in memory?
- What is broadcasting in NumPy?

---

## Phase 8 — Machine Learning Foundations
**Goal:** Understand ML concepts and build models using scikit-learn.

### What to Learn
- **ML Concepts to Internalize**
  - Supervised vs Unsupervised learning
  - Features, labels, training/validation/test split
  - Overfitting, underfitting, bias-variance tradeoff
  - Loss functions, optimization, gradient descent (conceptually)
  - Evaluation metrics: accuracy, precision, recall, F1, RMSE, ROC-AUC

- **Scikit-learn** — the standard ML library
  ```python
  from sklearn.model_selection import train_test_split
  from sklearn.preprocessing import StandardScaler
  from sklearn.linear_model import LogisticRegression
  from sklearn.metrics import classification_report
  
  X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
  
  model = LogisticRegression()
  model.fit(X_train, y_train)
  predictions = model.predict(X_test)
  print(classification_report(y_test, predictions))
  ```
  - Data preprocessing: `StandardScaler`, `LabelEncoder`, `OneHotEncoder`
  - Algorithms: Linear/Logistic Regression, Decision Trees, Random Forest, SVM, KNN, Naive Bayes
  - Cross-validation: `cross_val_score`, `GridSearchCV`
  - Pipelines: `Pipeline` — chain preprocessing + model
  - `joblib.dump/load` — save/load models

- **Feature Engineering**
  - Encoding categorical variables
  - Handling imbalanced datasets: SMOTE, class weights
  - Feature selection, dimensionality reduction (PCA)

### Project
**Email Spam Classifier** — Use a real spam dataset. Clean text data, extract features (TF-IDF), train multiple models, compare performance, save the best model, and wrap it in a FastAPI endpoint that classifies submitted text.

### Exercises
1. Train a decision tree and visualize it — understand how it makes decisions.
2. Compare 3 algorithms on the same dataset and explain the tradeoffs.
3. Use `GridSearchCV` to tune hyperparameters and report the improvement.

### Interview Questions
- What is the difference between `fit()`, `transform()`, and `fit_transform()`?
- Explain precision vs recall — when do you optimize for each?
- What is regularization and why is it used?
- What is cross-validation and why is it better than a single train/test split?

---

## Phase 9 — Deep Learning with PyTorch
**Goal:** Build and train neural networks using PyTorch — the preferred framework in AI research and engineering.

### What to Learn
- **PyTorch vs TensorFlow**
  - PyTorch: dynamic computation graph, more Pythonic, dominant in research and AI engineering
  - TensorFlow/Keras: static graph (TF 2.x improved this), dominant in production/mobile historically
  - Recommendation: Learn PyTorch first — it's what most cutting-edge models (GPT, BERT, etc.) are built with

- **PyTorch Core Concepts**
  ```python
  import torch
  import torch.nn as nn
  
  # Tensors (like numpy arrays but on GPU)
  x = torch.tensor([1.0, 2.0, 3.0])
  x = x.to("cuda")  # move to GPU
  
  # Neural network
  class MyModel(nn.Module):
      def __init__(self):
          super().__init__()
          self.fc1 = nn.Linear(784, 128)
          self.fc2 = nn.Linear(128, 10)
          self.relu = nn.ReLU()
      
      def forward(self, x):
          x = self.relu(self.fc1(x))
          return self.fc2(x)
  
  model = MyModel()
  optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
  criterion = nn.CrossEntropyLoss()
  ```
  - Forward pass → loss → `.backward()` (gradients) → optimizer step
  - `DataLoader`, `Dataset` — batch loading data
  - `torchvision` — pre-trained models, image transforms

- **Training Loop Pattern**
  ```python
  for epoch in range(num_epochs):
      model.train()
      for batch_x, batch_y in train_loader:
          optimizer.zero_grad()
          output = model(batch_x)
          loss = criterion(output, batch_y)
          loss.backward()
          optimizer.step()
      
      model.eval()
      with torch.no_grad():
          # validation loop
  ```

- **Neural Network Architectures**
  - Dense/Fully Connected Networks (MLP)
  - Convolutional Neural Networks (CNN) — for images
  - Recurrent Neural Networks / LSTM — for sequences (text)
  - Transformer architecture — the foundation of all modern LLMs

- **Transfer Learning**
  - Load a pre-trained model (ResNet, BERT, etc.)
  - Fine-tune on your task — saves massive training time/data
  - `from transformers import ...` — Hugging Face Transformers library

- **Hugging Face Transformers**
  ```python
  from transformers import pipeline
  
  classifier = pipeline("sentiment-analysis")
  result = classifier("I love learning Python!")
  ```
  - This is where deep learning meets practical AI engineering
  - Models Hub: thousands of pre-trained models ready to use

### Project
**Image Classifier + Text Sentiment API** — Train a CNN on CIFAR-10 (or use transfer learning with ResNet), and fine-tune a pre-trained BERT model for sentiment analysis. Serve both as FastAPI endpoints with model loading at startup.

### Exercises
1. Implement gradient descent from scratch (pure Python/NumPy) to understand backpropagation.
2. Add dropout and batch normalization to a model and observe the effect on overfitting.
3. Use Hugging Face to do text classification, named entity recognition, and text generation.

### Interview Questions
- What is the vanishing gradient problem? How do ReLU and residual connections address it?
- What is the difference between `model.train()` and `model.eval()` modes?
- Why do we call `optimizer.zero_grad()` before each training step?
- What is attention and why is it the core of transformer models?

---

## Phase 10 — AI Engineering
**Goal:** Build production AI applications using LLMs, agents, RAG, and vector databases.

### What to Learn
- **LLM APIs**
  ```python
  import anthropic
  
  client = anthropic.Anthropic()
  message = client.messages.create(
      model="claude-sonnet-4-6",
      max_tokens=1024,
      messages=[{"role": "user", "content": "Explain RAG in one paragraph"}]
  )
  ```
  - OpenAI SDK, Anthropic SDK — both follow similar patterns
  - Streaming responses: `stream=True` / `.stream()`
  - System prompts, conversation history management
  - Token counting, context window limits
  - Function/tool calling — let LLMs call your Python functions

- **Prompt Engineering**
  - System prompts, few-shot examples
  - Chain-of-thought prompting
  - Structured output (JSON mode)
  - Managing context windows
  - Avoiding hallucinations

- **RAG (Retrieval Augmented Generation)**
  ```
  User Query → Embed query → Search vector DB → Retrieve docs → 
  Stuff into prompt → LLM generates grounded answer
  ```
  - Document loading and chunking
  - Text embeddings (OpenAI, Sentence Transformers)
  - Vector databases: `chromadb`, `qdrant`, `pinecone`, `pgvector`
  - Similarity search: cosine similarity
  - Context stuffing strategies

- **LangChain / LlamaIndex**
  - High-level frameworks for chaining LLM calls
  - Agents, tools, memory, chains
  - Useful for rapid prototyping — learn the primitives too, not just the abstraction
  - LangGraph for agentic workflows with state machines

- **AI Agents**
  - ReAct pattern (Reason + Act)
  - Tool use / function calling
  - Memory: short-term (context), long-term (vector DB)
  - Multi-agent systems (Crew AI, AutoGen patterns)
  - Evaluation: how to test AI behavior

- **Production AI Systems**
  - Structured outputs with Pydantic + LLM
  - Streaming to the frontend (Server-Sent Events from FastAPI)
  - Caching LLM responses (Redis)
  - Rate limiting, cost tracking
  - Prompt versioning
  - Observability: LangSmith, Helicone, Langfuse
  - Async LLM calls in FastAPI

- **Vector Databases (deep dive)**
  ```python
  import chromadb
  
  client = chromadb.Client()
  collection = client.create_collection("docs")
  collection.add(documents=["..."], embeddings=[[...]], ids=["1"])
  results = collection.query(query_texts=["my question"], n_results=5)
  ```

### Project
**AI-Powered Knowledge Base API** — A FastAPI backend that:
1. Ingests documents (PDF, web URLs, text) via API
2. Chunks, embeds, and stores in a vector DB (ChromaDB or Qdrant)
3. Answers questions using RAG (retrieves relevant chunks → asks LLM)
4. Maintains conversation history per session
5. Streams responses back to the client
6. Includes rate limiting and cost tracking

This is a production-ready AI Engineering project.

### Exercises
1. Build a tool-using agent that can search the web, run Python code, and answer questions.
2. Implement semantic search over your own notes/documents using embeddings.
3. Compare RAG vs fine-tuning — when is each appropriate?

### Interview Questions
- What is RAG and when would you use it vs fine-tuning?
- How do vector embeddings represent semantic meaning?
- What are the tradeoffs between chunk size in a RAG system?
- How would you evaluate the quality of an LLM-based application?
- What is the difference between `temperature=0` and `temperature=1`?

---

## Summary Roadmap Timeline

| Phase | Topic | Duration | Key Project |
|-------|-------|----------|-------------|
| 1 | Python Syntax & Fundamentals | 1-2 weeks | CLI Budget Tracker |
| 2 | Pythonic Code & Advanced Features | 1-2 weeks | URL Shortener Library |
| 3 | Tooling, Testing & Project Structure | 1 week | Structured Package + Tests |
| 4 | Async Python | 1 week | Async API Aggregator |
| 5 | FastAPI REST APIs | 2 weeks | Task Management API |
| 6 | Databases & ORMs | 1-2 weeks | Full DB-backed API |
| 7 | NumPy & Pandas | 1-2 weeks | Data Analysis Report |
| 8 | Machine Learning | 2-3 weeks | Spam Classifier API |
| 9 | Deep Learning & PyTorch | 3-4 weeks | Image + Sentiment API |
| 10 | AI Engineering | 4+ weeks | Knowledge Base AI |

**Total: ~5-6 months** at a pace of 1-2 focused hours/day.

---

## Resources (Curated)

- **Documentation First**: Python docs, FastAPI docs, PyTorch docs — always the primary source
- **Fast.ai** — Practical Deep Learning course (top-down, project-first)
- **Andrej Karpathy's "Neural Networks: Zero to Hero"** — best from-scratch DL course
- **Hugging Face Course** — NLP + Transformers
- **Full Stack FastAPI Template** — official FastAPI production template to study
- **Anthropic & OpenAI Cookbooks** — AI engineering patterns

---

## Teaching Method

Teach one phase at a time. Each lesson should:
1. Start with a Node.js ↔ Python comparison where relevant
2. Explain the concept with minimal code
3. Show a complete working example
4. Give 3 exercises to complete independently
5. Provide interview questions to cement understanding
6. Only advance when the project is done and exercises pass

**Do not rush.** Depth in each phase compounds into mastery in Phase 10.
