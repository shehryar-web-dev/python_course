# ============================================================
# PHASE 2 — LESSON 5: Object-Oriented Python
# Classes, dunder methods, dataclasses, ABCs
# ============================================================
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


# ── 1. CLASSES — BASICS ──────────────────────────────────────
# JS:  class Animal { constructor(name) { this.name = name; } }
# PY:  class Animal:  def __init__(self, name): self.name = name
#
# KEY DIFFERENCE: `self` is explicit in EVERY method (unlike JS `this`)
# It's just a convention name — Python passes the instance automatically.

class Animal:
    # Class variable — shared by ALL instances (like static in JS)
    count = 0

    def __init__(self, name: str, species: str):
        # Instance variables — unique per instance
        self.name = name
        self.species = species
        Animal.count += 1       # access class variable via class name

    def speak(self) -> str:
        return f"{self.name} makes a sound"

    def __repr__(self) -> str:
        # __repr__: unambiguous representation — for devs (REPL, logging)
        # Goal: ideally valid Python to recreate the object
        return f"Animal(name={self.name!r}, species={self.species!r})"

    def __str__(self) -> str:
        # __str__: human-readable — for print() and str()
        return f"{self.name} the {self.species}"


cat = Animal("Whiskers", "cat")
dog = Animal("Rex", "dog")
print(repr(cat))    # Animal(name='Whiskers', species='cat')
print(str(cat))     # Whiskers the cat
print(cat)          # Whiskers the cat  (print uses __str__)
print(Animal.count) # 2


# ── 2. INHERITANCE ───────────────────────────────────────────
# JS:  class Dog extends Animal { }
# PY:  class Dog(Animal):

class Dog(Animal):
    def __init__(self, name: str, breed: str):
        super().__init__(name, species="dog")   # call parent __init__
        self.breed = breed
        self.tricks: list[str] = []

    def speak(self) -> str:
        return f"{self.name} barks!"     # override parent method

    def learn_trick(self, trick: str) -> None:
        self.tricks.append(trick)

    def perform(self) -> str:
        if not self.tricks:
            return f"{self.name} doesn't know any tricks."
        return f"{self.name} performs: {', '.join(self.tricks)}"

rex = Dog("Rex", "Labrador")
print(rex.speak())          # Rex barks!
print(isinstance(rex, Dog))    # True
print(isinstance(rex, Animal)) # True — Dog IS an Animal


# ── 3. DUNDER (MAGIC) METHODS ────────────────────────────────
# These let your objects work with Python operators and built-ins.
# No JS equivalent — Python uses these everywhere.

class Vector:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

    def __add__(self, other):          # v1 + v2
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):          # v1 - v2
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):         # v * 3
        return Vector(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar):        # 3 * v (reverse order)
        return self.__mul__(scalar)

    def __abs__(self):                 # abs(v) — magnitude
        return (self.x**2 + self.y**2) ** 0.5

    def __eq__(self, other):           # v1 == v2
        return self.x == other.x and self.y == other.y

    def __len__(self):                 # len(v)
        return 2    # 2D vector always has 2 components

    def __getitem__(self, index):      # v[0], v[1]
        return (self.x, self.y)[index]

    def __iter__(self):                # for component in v:
        yield self.x
        yield self.y

    def __bool__(self):                # if v:
        return self.x != 0 or self.y != 0


v1 = Vector(1, 2)
v2 = Vector(3, 4)
print(v1 + v2)          # Vector(4, 6)
print(v1 * 3)           # Vector(3, 6)
print(3 * v1)           # Vector(3, 6) — uses __rmul__
print(abs(v2))          # 5.0
print(v1 == Vector(1, 2))  # True
print(len(v1))          # 2
print(v2[0], v2[1])     # 3 4
print(list(v1))         # [1, 2]
print(bool(Vector(0, 0)))   # False


# ── 4. @DATACLASS — WRITE LESS BOILERPLATE ───────────────────
# Like TypeScript interfaces with defaults.
# Auto-generates __init__, __repr__, __eq__ for you.

@dataclass
class User:
    name: str
    email: str
    age: int = 0                          # default value
    tags: list[str] = field(default_factory=list)   # mutable default — use field()
    _id: int = field(default=0, repr=False)          # hidden from repr

@dataclass(frozen=True)    # immutable — all fields are read-only after init
class Point:
    x: float
    y: float

u = User(name="Alice", email="alice@example.com", age=30)
u.tags.append("admin")
print(u)   # User(name='Alice', email='alice@example.com', age=30, tags=['admin'])

p = Point(1.0, 2.0)
# p.x = 5.0   # FrozenInstanceError — frozen dataclass is immutable

# @dataclass vs regular class:
# - Use @dataclass for data containers (records, API response models, configs)
# - Use regular class when you need custom __init__ logic or complex behavior


# ── 5. ABSTRACT BASE CLASSES (ABC) ───────────────────────────
# Force subclasses to implement specific methods.
# Like TypeScript interfaces but enforced at instantiation time.

class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        """Return the area of the shape."""
        ...

    @abstractmethod
    def perimeter(self) -> float:
        """Return the perimeter of the shape."""
        ...

    def describe(self) -> str:
        return f"{type(self).__name__}: area={self.area():.2f}, perimeter={self.perimeter():.2f}"

class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)

class Circle(Shape):
    def __init__(self, radius: float):
        self.radius = radius

    def area(self) -> float:
        import math
        return math.pi * self.radius ** 2

    def perimeter(self) -> float:
        import math
        return 2 * math.pi * self.radius

# Shape()     # TypeError — can't instantiate abstract class
rect = Rectangle(4, 5)
circ = Circle(3)
print(rect.describe())
print(circ.describe())

# Polymorphism — treat all shapes the same way
shapes: list[Shape] = [rect, circ, Rectangle(2, 2)]
total_area = sum(s.area() for s in shapes)
print(f"Total area: {total_area:.2f}")


# ── 6. PROPERTIES — COMPUTED ATTRIBUTES ──────────────────────
class Temperature:
    def __init__(self, celsius: float = 0):
        self._celsius = celsius    # private by convention (single underscore)

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float):
        if value < -273.15:
            raise ValueError("Temperature below absolute zero!")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:         # computed, no setter needed
        return self._celsius * 9/5 + 32

    @property
    def kelvin(self) -> float:
        return self._celsius + 273.15

t = Temperature(100)
print(t.celsius)     # 100
print(t.fahrenheit)  # 212.0
print(t.kelvin)      # 373.15
t.celsius = 0
# t.celsius = -999   # ValueError


# ── 7. NAME MANGLING — TRUE PRIVATE ──────────────────────────
# Python conventions:
# _single    → private by convention (can still access, just don't)
# __double   → name-mangled — harder to access from outside
# __dunder__ → special Python methods — don't use this naming yourself

class BankAccount:
    def __init__(self, balance: float):
        self.__balance = balance    # name-mangled to _BankAccount__balance

    def deposit(self, amount: float):
        if amount > 0:
            self.__balance += amount

    def get_balance(self) -> float:
        return self.__balance

account = BankAccount(1000)
account.deposit(500)
print(account.get_balance())          # 1500
# print(account.__balance)           # AttributeError
print(account._BankAccount__balance) # 1500 — accessible but discouraged
