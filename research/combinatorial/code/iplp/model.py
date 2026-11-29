"""Standardized exact representations for integer and linear programs.

All instance coefficients are stored as Python integers. Rational
inputs are normalized by scaling with the least common multiple of the
denominators, which preserves the feasible set exactly.
"""

from dataclasses import dataclass, field
from fractions import Fraction
from hashlib import sha256
import json
from math import lcm
from pathlib import Path


@dataclass(frozen=True)
class IPInstance:
    """min c^T x subject to A x <= b with x in {0, 1}^n.

    A holds m tuples of n integers, b and c are tuples of integers.
    The metadata dict records generating parameters and known facts
    and must stay JSON serializable.
    """

    n: int
    A: tuple
    b: tuple
    c: tuple
    name: str = ""
    family: str = ""
    metadata: dict = field(default_factory=dict)

    def __post_init__(self):
        if len(self.A) != len(self.b):
            raise ValueError("A and b must have the same number of rows")
        for row in self.A:
            if len(row) != self.n:
                raise ValueError("every row of A must have n entries")
        if len(self.c) != self.n:
            raise ValueError("c must have n entries")

    @property
    def m(self):
        return len(self.b)

    @property
    def nnz(self):
        return sum(1 for row in self.A for v in row if v != 0)

    def max_abs_coeff(self):
        values = [abs(v) for row in self.A for v in row]
        values += [abs(v) for v in self.b]
        values += [abs(v) for v in self.c]
        return max(values) if values else 0

    def encoding_length(self):
        """Return the total binary encoding length of the input."""
        bits = 0
        for v in [*self.b, *self.c, *[v for row in self.A for v in row]]:
            bits += (v.bit_length() + 1) if v != 0 else 1
        return bits

    def lp_relaxation(self):
        """Return min c^T x, A x <= b, 0 <= x <= 1 as an LPInstance."""
        rows = list(self.A)
        rhs = list(self.b)
        for j in range(self.n):
            row = [0] * self.n
            row[j] = 1
            rows.append(tuple(row))
            rhs.append(1)
        return LPInstance(c=self.c, A=tuple(rows), b=tuple(rhs),
                          n=self.n, name=self.name + " lp relaxation")

    def objective_at(self, x):
        """Return c^T x exactly for any iterable x."""
        return Fraction(sum(self.c[j] * Fraction(x[j])
                            for j in range(self.n)))

    def sha256(self):
        return sha256(self.to_json().encode("utf-8")).hexdigest()

    def to_dict(self):
        return {
            "n": self.n,
            "m": self.m,
            "A": [list(row) for row in self.A],
            "b": list(self.b),
            "c": list(self.c),
            "name": self.name,
            "family": self.family,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            n=data["n"],
            A=tuple(tuple(row) for row in data["A"]),
            b=tuple(data["b"]),
            c=tuple(data["c"]),
            name=data.get("name", ""),
            family=data.get("family", ""),
            metadata=data.get("metadata", {}),
        )

    @classmethod
    def from_rational(cls, n, A, b, c, **kwargs):
        """Build an integer-coefficient instance from rational data."""
        scale = 1
        for q in [q for row in A for q in row] + list(b) + list(c):
            if q:
                scale = lcm(scale, Fraction(q).denominator)
        rows = tuple(tuple(int(Fraction(q) * scale) for q in row)
                     for row in A)
        return cls(
            n=n,
            A=rows,
            b=tuple(int(Fraction(q) * scale) for q in b),
            c=tuple(int(Fraction(q) * scale) for q in c),
            **kwargs,
        )

    def to_json(self):
        return json.dumps(self.to_dict(), sort_keys=True)

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path):
        return cls.from_dict(
            json.loads(Path(path).read_text(encoding="utf-8")))


@dataclass(frozen=True)
class LPInstance:
    """min c^T x subject to A x <= b and x >= 0.

    Coefficients may be integers or Fractions. Bounds are expressed as
    explicit rows so every solver backend sees one uniform form.
    """

    c: tuple
    A: tuple
    b: tuple
    n: int
    name: str = ""

    def __post_init__(self):
        if len(self.A) != len(self.b):
            raise ValueError("A and b must have the same number of rows")
        for row in self.A:
            if len(row) != self.n:
                raise ValueError("every row of A must have n entries")
        if len(self.c) != self.n:
            raise ValueError("c must have n entries")

    @property
    def m(self):
        return len(self.b)

    @property
    def nnz(self):
        return sum(1 for row in self.A for v in row if v != 0)


@dataclass
class CandidateResult:
    """Outcome of a candidate algorithm.

    status is one of optimal, infeasible, unknown, error. For optimal
    results x is a tuple of 0/1 entries and objective is an int or
    Fraction equal to c^T x. formulations carries any formulation the
    candidate produced so the evaluator can track its size.
    """

    status: str
    x: object = None
    objective: object = None
    metrics: dict = field(default_factory=dict)
    note: str = ""
    formulations: tuple = ()


@dataclass(frozen=True)
class Formulation:
    """Size record of a formulation produced by a candidate."""

    kind: str
    rows: int
    cols: int
    nnz: int
    max_abs_coeff: int
    note: str = ""
