"""
Exercise 01 — Pagination with Query Parameters

Goal: Add page/limit pagination to a FastAPI list endpoint.

In Express you might do:
    app.get('/items', (req, res) => {
      const page  = parseInt(req.query.page)  || 1;
      const limit = parseInt(req.query.limit) || 20;
      ...
    })

In FastAPI, Query() gives you validation + docs for free.

Run:  uvicorn exercise_01:app --reload
Docs: http://localhost:8000/docs
"""
from fastapi import FastAPI, Query
from pydantic import BaseModel

app = FastAPI(title="Pagination Exercise")

# ── Fake dataset ──────────────────────────────────────────────
ITEMS = [{"id": i, "name": f"Item {i}"} for i in range(1, 101)]  # 100 items


class PaginatedResponse(BaseModel):
    total: int
    page: int
    limit: int
    pages: int
    items: list[dict]


# ── Route with pagination ─────────────────────────────────────
@app.get("/items", response_model=PaginatedResponse)
def list_items(
    page: int  = Query(default=1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(default=10, ge=1, le=100, description="Items per page"),
    search: str | None = Query(default=None, description="Filter by name"),
) -> PaginatedResponse:
    filtered = ITEMS
    if search:
        filtered = [i for i in ITEMS if search.lower() in i["name"].lower()]

    total = len(filtered)
    pages = (total + limit - 1) // limit     # ceiling division
    offset = (page - 1) * limit
    page_items = filtered[offset : offset + limit]

    return PaginatedResponse(
        total=total,
        page=page,
        limit=limit,
        pages=pages,
        items=page_items,
    )


# ── Assertions (run without uvicorn) ─────────────────────────
if __name__ == "__main__":
    from fastapi.testclient import TestClient

    client = TestClient(app)

    # Default page
    r = client.get("/items")
    body = r.json()
    assert r.status_code == 200
    assert body["total"] == 100
    assert body["pages"] == 10
    assert len(body["items"]) == 10
    assert body["items"][0]["id"] == 1

    # Page 2
    r = client.get("/items?page=2&limit=10")
    assert r.json()["items"][0]["id"] == 11

    # Search filter
    r = client.get("/items?search=Item+5")
    data = r.json()
    assert all("5" in item["name"] for item in data["items"])

    # Limit too high → 422
    r = client.get("/items?limit=9999")
    assert r.status_code == 422

    print("All pagination assertions passed!")
