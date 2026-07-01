"""
Phase 6 — Lesson 5: Redis & NoSQL

Redis: in-memory key-value store — used for caching, sessions, rate limiting,
pub/sub, queues. Same concept as in Node.js, just different client library.

MongoDB/NoSQL: document database.
  pymongo  = sync driver (like the native MongoDB Node.js driver)
  motor    = async driver (like mongooseDB but async)
  beanie   = async ODM (like Mongoose for FastAPI)

This lesson uses fakeredis (no Redis server needed) to demonstrate patterns.
Install: uv add redis fakeredis
"""

# ─────────────────────────────────────────────────────────────
# PART A — Redis
# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("PART A — Redis")
print("=" * 60)

redis_intro = """
JS (ioredis):                   Python (redis-py):
  const redis = new Redis()       import redis
  await redis.set('key', 'val')   r = redis.Redis(...)
  await redis.get('key')          r.set('key', 'val')
  await redis.del('key')          r.get('key')             # returns bytes
  await redis.expire('key', 60)   r.delete('key')
                                  r.expire('key', 60)
                                  r.get('key').decode()    # bytes → str

Or use decode_responses=True to get strings automatically.

Connection string:
  JS:     new Redis("redis://localhost:6379")
  Python: redis.Redis.from_url("redis://localhost:6379", decode_responses=True)
"""
print(redis_intro)

# Use fakeredis so this runs without a Redis server
try:
    import fakeredis
    r = fakeredis.FakeRedis(decode_responses=True)
    print("Using fakeredis (same API as real redis-py)\n")
except ImportError:
    print("Install fakeredis: uv add fakeredis")
    print("Skipping Redis demos...")
    r = None


# ── 1. Basic operations ───────────────────────────────────────
if r:
    print("── 1. Basic string operations ──")
    r.set("greeting", "Hello, Redis!")
    print(f"GET greeting: {r.get('greeting')}")

    r.set("counter", 0)
    r.incr("counter")
    r.incr("counter")
    r.incr("counter")
    print(f"INCR counter: {r.get('counter')}")

    r.set("temp_key", "I expire in 5 seconds", ex=5)   # ex = seconds TTL
    print(f"TTL temp_key: {r.ttl('temp_key')}s")

    r.delete("greeting")
    print(f"After DELETE: {r.get('greeting')}")    # None


# ── 2. Common data structures ─────────────────────────────────
if r:
    print("\n── 2. Data structures ──")

    # Hash (like a dict in one key) — good for user sessions
    r.hset("user:1", mapping={"name": "Alice", "email": "alice@ex.com", "role": "admin"})
    print(f"HGET user:1 name: {r.hget('user:1', 'name')}")
    print(f"HGETALL user:1: {r.hgetall('user:1')}")

    # List — queue / recent activity
    r.rpush("feed:1", "post:100", "post:101", "post:102")
    print(f"LRANGE feed: {r.lrange('feed:1', 0, -1)}")
    latest = r.lpop("feed:1")    # pop from left = dequeue
    print(f"LPOP: {latest}")

    # Sorted Set — leaderboard
    r.zadd("leaderboard", {"alice": 1500, "bob": 1200, "carol": 1800})
    top = r.zrevrange("leaderboard", 0, 2, withscores=True)
    print(f"Top 3 leaderboard: {top}")

    # Set — tags, unique visitors
    r.sadd("tags:post:1", "python", "fastapi", "database")
    r.sadd("tags:post:2", "python", "asyncio")
    common = r.sinter("tags:post:1", "tags:post:2")
    print(f"Common tags: {common}")


# ── 3. Caching pattern ────────────────────────────────────────
print("\n── 3. Cache-aside pattern ──")

import json
import time

def get_user_from_db(user_id: int) -> dict:
    """Simulate a slow DB call."""
    time.sleep(0.05)    # 50ms DB latency
    return {"id": user_id, "name": "Alice", "email": "alice@ex.com"}


def get_user_cached(user_id: int) -> dict:
    """
    Cache-aside: check cache → if miss, hit DB → store in cache.
    JS equivalent with ioredis:
      const cached = await redis.get(`user:${id}`)
      if (cached) return JSON.parse(cached)
      const user = await db.findUser(id)
      await redis.set(`user:${id}`, JSON.stringify(user), 'EX', 300)
      return user
    """
    if r is None:
        return get_user_from_db(user_id)

    cache_key = f"user:{user_id}"
    cached = r.get(cache_key)
    if cached:
        print(f"  CACHE HIT  for key={cache_key}")
        return json.loads(cached)

    print(f"  CACHE MISS for key={cache_key} — hitting DB")
    user = get_user_from_db(user_id)
    r.set(cache_key, json.dumps(user), ex=300)   # 5 min TTL
    return user


t0 = time.perf_counter()
u1 = get_user_cached(1)
print(f"  First call (DB):    {(time.perf_counter()-t0)*1000:.1f}ms  → {u1['name']}")

t0 = time.perf_counter()
u2 = get_user_cached(1)
print(f"  Second call (cache): {(time.perf_counter()-t0)*1000:.1f}ms  → {u2['name']}")


# ── 4. FastAPI cache decorator pattern ───────────────────────
print("\n── 4. FastAPI cache decorator ──")

cache_decorator = """
import functools, json
from fastapi import Depends
from redis import Redis

def cached(ttl: int = 60):
    \"\"\"Decorator that caches a route's return value in Redis.\"\"\"
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, redis: Redis = Depends(get_redis), **kwargs):
            key = f"{func.__name__}:{args}:{kwargs}"
            cached_val = redis.get(key)
            if cached_val:
                return json.loads(cached_val)
            result = await func(*args, **kwargs)
            redis.set(key, json.dumps(result), ex=ttl)
            return result
        return wrapper
    return decorator

@app.get("/products")
@cached(ttl=300)
async def list_products(db=Depends(get_db)):
    return await db.fetch_all_products()

Note: For production use the `fastapi-cache2` library which handles
this pattern cleanly and supports async Redis.
"""
print(cache_decorator)


# ── 5. Rate limiting with Redis ───────────────────────────────
if r:
    print("── 5. Rate limiting ──")

    def check_rate_limit(user_id: int, limit: int = 5, window_seconds: int = 60) -> bool:
        """
        Sliding window rate limiter using Redis.
        Returns True if under limit, False if exceeded.

        JS equivalent:
          const key = `ratelimit:${userId}`
          const count = await redis.incr(key)
          if (count === 1) await redis.expire(key, window)
          return count <= limit
        """
        key = f"ratelimit:{user_id}"
        current = r.incr(key)
        if current == 1:
            r.expire(key, window_seconds)
        return current <= limit

    user_id = 42
    for i in range(7):
        allowed = check_rate_limit(user_id, limit=5, window_seconds=10)
        status = "✓ allowed" if allowed else "✗ BLOCKED"
        count = r.get(f"ratelimit:{user_id}")
        print(f"  Request {i+1}: {status} (count={count})")


# ─────────────────────────────────────────────────────────────
# PART B — MongoDB / NoSQL Overview
# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("PART B — MongoDB / NoSQL (overview)")
print("=" * 60)

mongo_overview = """
When to use MongoDB instead of PostgreSQL:
  ✅ Schema changes frequently (early-stage products)
  ✅ Storing nested/hierarchical data (JSON-like documents)
  ✅ Event logs, user activity feeds (write-heavy, flexible schema)
  ✅ Real-time apps with rapidly changing data structures
  ❌ Don't use for: financial data, anything needing ACID joins

Python MongoDB libraries:
  pymongo     — sync driver (like the official MongoDB Node.js driver)
  motor       — async driver (built on pymongo, uses asyncio)
  beanie      — async ODM that uses Pydantic models (like Mongoose)

Beanie (recommended for FastAPI):
  from beanie import Document, init_beanie
  from pydantic import Field

  class Task(Document):
      title: str
      status: str = "todo"
      tags: list[str] = Field(default_factory=list)

      class Settings:
          name = "tasks"    # MongoDB collection name

  # Create
  task = Task(title="Build API", tags=["python", "fastapi"])
  await task.insert()

  # Find
  tasks = await Task.find(Task.status == "todo").to_list()

  # Update
  await task.set({Task.status: "done"})

  # Delete
  await task.delete()

  # In FastAPI lifespan:
  @asynccontextmanager
  async def lifespan(app):
      client = AsyncIOMotorClient("mongodb://localhost:27017")
      await init_beanie(database=client.mydb, document_models=[Task])
      yield
      client.close()

JS comparison (Mongoose):
  const taskSchema = new Schema({ title: String, status: String })
  const Task = model('Task', taskSchema)
  const task = new Task({ title: 'Build API' })
  await task.save()
  const tasks = await Task.find({ status: 'todo' })
"""
print(mongo_overview)


# ─────────────────────────────────────────────────────────────
# PART C — When to pick which database
# ─────────────────────────────────────────────────────────────
print("=" * 60)
print("PART C — Database decision guide")
print("=" * 60)

decision_guide = """
┌─────────────────┬──────────────────────────────────────────┐
│ Need            │ Use                                      │
├─────────────────┼──────────────────────────────────────────┤
│ General app DB  │ PostgreSQL (+ SQLAlchemy + Alembic)      │
│ Dev / testing   │ SQLite (built-in, no server)             │
│ Flexible schema │ MongoDB (+ beanie or motor)              │
│ Caching         │ Redis                                    │
│ Sessions        │ Redis (with TTL)                         │
│ Rate limiting   │ Redis                                    │
│ Message queue   │ Redis Streams or RabbitMQ                │
│ Full-text search│ Elasticsearch or PostgreSQL tsvector     │
│ Vector search   │ pgvector or Qdrant (Phase 10)            │
└─────────────────┴──────────────────────────────────────────┘

For AI Engineering (Phase 10):
  - PostgreSQL: user data, tasks, sessions
  - Redis: response caching, rate limiting LLM calls
  - Qdrant/pgvector: vector embeddings for RAG
"""
print(decision_guide)

print("Lesson 5 complete — see the project/ folder for the full app!")
