# ============================================================
# PHASE 5 — LESSON 2: Pydantic Models — FastAPI's Killer Feature
# ============================================================
# Pydantic is what makes FastAPI dramatically better than Express.
# JS equivalent: zod + TypeScript interfaces, but auto-wired into
# route handlers — no manual .parse() calls anywhere.
#
# Install: uv add pydantic[email]
# ============================================================
from datetime import datetime
from enum import Enum
from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    field_validator,
    model_validator,
    computed_field,
    ConfigDict,
)


# ══════════════════════════════════════════════════════════════
# 1. BASIC MODEL
# ══════════════════════════════════════════════════════════════

class User(BaseModel):
    id: int
    name: str
    email: str
    age: int = 0            # optional with default
    is_active: bool = True

# Create from dict (like parsing a JSON body):
user = User(id=1, name="Alice", email="alice@example.com", age=30)
print(user)
print(user.name)              # attribute access
print(user.model_dump())      # → dict (like .toJSON())
print(user.model_dump_json()) # → JSON string

# Validation runs on construction:
try:
    bad = User(id="not-an-int", name="Bob", email="b@b.com")
except Exception as e:
    print(f"Validation error: {e}")   # id must be int


# ══════════════════════════════════════════════════════════════
# 2. FIELD() — ADD METADATA AND VALIDATION
# ══════════════════════════════════════════════════════════════
# Like zod's .min(), .max(), .regex() but declarative

class Product(BaseModel):
    name: str = Field(
        ...,                    # ... = required (no default)
        min_length=2,
        max_length=100,
        description="Product name",
        examples=["Python Book"],
    )
    price: float = Field(..., gt=0, description="Price in USD, must be positive")
    discount: float = Field(default=0.0, ge=0, le=1, description="0.0 to 1.0")
    sku: str = Field(
        ...,
        pattern=r"^[A-Z]{3}-\d{4}$",   # e.g. "PYT-1234"
        description="Stock keeping unit",
    )
    tags: list[str] = Field(default_factory=list, max_length=10)

p = Product(name="FastAPI Book", price=29.99, sku="FAP-0001")
print(p)

try:
    Product(name="X", price=-5, sku="invalid")   # multiple validation errors
except Exception as e:
    print(f"Errors: {e}")


# ══════════════════════════════════════════════════════════════
# 3. ENUMS — CONSTRAINED CHOICES
# ══════════════════════════════════════════════════════════════

class UserRole(str, Enum):      # str Enum → serializes as string value
    admin  = "admin"
    editor = "editor"
    viewer = "viewer"

class TaskStatus(str, Enum):
    todo       = "todo"
    in_progress = "in_progress"
    done       = "done"
    cancelled  = "cancelled"

class Task(BaseModel):
    title: str
    status: TaskStatus = TaskStatus.todo
    assigned_role: UserRole = UserRole.viewer

t = Task(title="Write tests", status="in_progress")   # string auto-coerced to Enum
print(t.status)           # TaskStatus.in_progress
print(t.status.value)     # "in_progress"
print(t.model_dump())     # {"title": ..., "status": "in_progress", ...}


# ══════════════════════════════════════════════════════════════
# 4. FIELD VALIDATORS — CUSTOM VALIDATION LOGIC
# ══════════════════════════════════════════════════════════════

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr          # validates email format (needs pydantic[email])
    password: str
    confirm_password: str
    age: int

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        v = v.strip()
        if not v.replace("_", "").isalnum():
            raise ValueError("Username must be alphanumeric (underscores allowed)")
        return v.lower()    # normalize to lowercase

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v

    @field_validator("age")
    @classmethod
    def must_be_adult(cls, v: int) -> int:
        if v < 18:
            raise ValueError("Must be 18 or older to register")
        return v

    @model_validator(mode="after")   # runs AFTER all field validators
    def passwords_match(self) -> "RegisterRequest":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self

try:
    r = RegisterRequest(
        username="alice_dev",
        email="alice@example.com",
        password="secure123",
        confirm_password="secure123",
        age=25,
    )
    print(f"Valid registration: {r.username}")
except Exception as e:
    print(f"Error: {e}")

try:
    RegisterRequest(
        username="alice!",          # invalid chars
        email="not-an-email",       # invalid email
        password="short",           # too short
        confirm_password="mismatch",
        age=16,                     # underage
    )
except Exception as e:
    print(f"Multiple errors caught: {e}")


# ══════════════════════════════════════════════════════════════
# 5. COMPUTED FIELDS — DERIVED PROPERTIES
# ══════════════════════════════════════════════════════════════

class OrderItem(BaseModel):
    product_name: str
    quantity: int
    unit_price: float

    @computed_field                 # included in serialization
    @property
    def total_price(self) -> float:
        return round(self.quantity * self.unit_price, 2)

class Order(BaseModel):
    id: int
    items: list[OrderItem]
    discount_percent: float = 0.0

    @computed_field
    @property
    def subtotal(self) -> float:
        return round(sum(item.total_price for item in self.items), 2)

    @computed_field
    @property
    def total(self) -> float:
        discount = self.subtotal * (self.discount_percent / 100)
        return round(self.subtotal - discount, 2)

order = Order(
    id=1,
    items=[
        OrderItem(product_name="Book", quantity=2, unit_price=15.00),
        OrderItem(product_name="Course", quantity=1, unit_price=49.99),
    ],
    discount_percent=10,
)
print(order.model_dump())


# ══════════════════════════════════════════════════════════════
# 6. REQUEST vs RESPONSE MODELS — THE PATTERN
# ══════════════════════════════════════════════════════════════
# Use SEPARATE models for create/update/response.
# Never expose sensitive fields (passwords, internal IDs) in responses.

class UserCreate(BaseModel):    # what the client sends (POST body)
    name: str = Field(..., min_length=2)
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserUpdate(BaseModel):    # what the client sends (PATCH body)
    name: str | None = None     # all fields optional for partial update
    email: EmailStr | None = None

class UserInDB(BaseModel):      # what's stored in the database
    id: int
    name: str
    email: str
    hashed_password: str
    created_at: datetime
    is_active: bool = True

class UserOut(BaseModel):       # what the API returns
    id: int
    name: str
    email: str
    created_at: datetime
    is_active: bool
    # NO password fields ever leave the server!

# In FastAPI route:
# @app.post("/users", response_model=UserOut)
# def create_user(body: UserCreate) -> UserInDB:
#     user = save_to_db(body)   # UserInDB with hashed_password
#     return user               # FastAPI filters to UserOut via response_model


# ══════════════════════════════════════════════════════════════
# 7. NESTED MODELS
# ══════════════════════════════════════════════════════════════

class Address(BaseModel):
    street: str
    city: str
    country: str = "DE"
    postal_code: str

class Company(BaseModel):
    name: str
    address: Address

class FullUser(BaseModel):
    id: int
    name: str
    email: EmailStr
    address: Address | None = None
    company: Company | None = None
    tags: list[str] = []

fu = FullUser(
    id=1,
    name="Alice",
    email="alice@example.com",
    address={"street": "Hauptstr. 1", "city": "Berlin", "postal_code": "10115"},
    tags=["admin", "beta-user"],
)
print(fu.model_dump())
print(fu.address.city)  # "Berlin"

# Parse from JSON string:
json_str = '{"id": 2, "name": "Bob", "email": "bob@example.com"}'
bob = FullUser.model_validate_json(json_str)
print(bob)


# ══════════════════════════════════════════════════════════════
# 8. MODEL CONFIG — CONTROL SERIALIZATION BEHAVIOR
# ══════════════════════════════════════════════════════════════

class APIResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,     # allow both alias and field name
        str_strip_whitespace=True, # auto-strip whitespace from strings
        str_to_lower=False,
        json_schema_extra={        # add example to OpenAPI docs
            "example": {
                "id": 1,
                "name": "Alice",
                "email": "alice@example.com",
            }
        },
    )

    id: int
    name: str
    email: str

# Aliases — useful when DB column names differ from API field names
from pydantic import Field as F

class DBModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: int = F(..., alias="userId")     # JSON uses camelCase, Python uses snake_case
    first_name: str = F(..., alias="firstName")

db = DBModel(**{"userId": 1, "firstName": "Alice"})   # from camelCase JSON
print(db.user_id, db.first_name)    # access via Python snake_case names
print(db.model_dump(by_alias=True)) # serialize back to camelCase
