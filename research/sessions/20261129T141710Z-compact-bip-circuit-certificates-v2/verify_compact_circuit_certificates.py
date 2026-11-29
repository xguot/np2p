"""Exact checks for compact Boolean-ideal certificate constructions.

This is a session-local proof checker, not a BIP candidate.  It checks the
explicit symmetric-family construction by expanding its generated arithmetic
circuit over Q for small sizes, and checks the stated Fermat-multiplier
counterexample.  Universal claims are proved in the session report.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import factorial, prod


Poly1 = list[Fraction]
Monomial = tuple[int, ...]
Poly = dict[Monomial, Fraction]


def add1(left: Poly1, right: Poly1) -> Poly1:
    out = [Fraction(0)] * max(len(left), len(right))
    for i, value in enumerate(left):
        out[i] += value
    for i, value in enumerate(right):
        out[i] += value
    return out


def scale1(poly: Poly1, scalar: Fraction) -> Poly1:
    return [scalar * value for value in poly]


def mul1(poly: Poly1, linear: Poly1) -> Poly1:
    out = [Fraction(0)] * (len(poly) + len(linear) - 1)
    for i, a in enumerate(poly):
        for j, b in enumerate(linear):
            out[i + j] += a * b
    return out


def interpolate_reciprocal(m: int, offset: int) -> Poly1:
    """Interpolate 1/(2k+offset) at k=0,...,m by exact Lagrange form."""
    result = [Fraction(0)] * (m + 1)
    for k in range(m + 1):
        basis = [Fraction(1)]
        denominator = 1
        for j in range(m + 1):
            if j == k:
                continue
            basis = mul1(basis, [Fraction(-j), Fraction(1)])
            denominator *= k - j
        term = scale1(
            basis,
            Fraction(1, (2 * k + offset) * denominator),
        )
        result = add1(result, term)
    return result


def trim1(poly: Poly1) -> Poly1:
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def univariate_mul(left: Poly1, right: Poly1) -> Poly1:
    out = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return out


def verify_interpolation(m: int, h0: Poly1, h1: Poly1) -> tuple[Fraction, Fraction]:
    for k in range(m + 1):
        assert sum(c * k**i for i, c in enumerate(h0)) == Fraction(1, 2 * k - 1)
        assert sum(c * k**i for i, c in enumerate(h1)) == Fraction(1, 2 * k + 2)

    p0 = univariate_mul([Fraction(-1), Fraction(2)], h0)
    p0[0] -= 1
    p1 = univariate_mul([Fraction(2), Fraction(2)], h1)
    p1[0] -= 1
    p0 = trim1(p0)
    p1 = trim1(p1)
    # R(y) = product_{k=0}^m (y-k), including the k=0 factor.
    roots = [Fraction(1)]
    for k in range(m + 1):
        roots = univariate_mul(roots, [Fraction(-k), Fraction(1)])
    c0 = 2 * h0[m]
    c1 = 2 * h1[m]
    assert trim1(p0) == trim1(scale1(roots, c0))
    assert trim1(p1) == trim1(scale1(roots, c1))
    return c0, c1


class CircuitBuilder:
    """Small DAG builder; constants are exact rationals."""

    def __init__(self) -> None:
        self.nodes: list[tuple] = []

    def const(self, value: int | Fraction) -> int:
        value = Fraction(value)
        self.nodes.append(("const", value))
        return len(self.nodes) - 1

    def var(self, name: str) -> int:
        self.nodes.append(("var", name))
        return len(self.nodes) - 1

    def add(self, left: int, right: int) -> int:
        self.nodes.append(("add", left, right))
        return len(self.nodes) - 1

    def mul(self, left: int, right: int) -> int:
        self.nodes.append(("mul", left, right))
        return len(self.nodes) - 1


def build_horner(builder: CircuitBuilder, coefficients: Poly1, y: int) -> int:
    result = builder.const(coefficients[-1])
    for coefficient in reversed(coefficients[:-1]):
        result = builder.add(
            builder.mul(result, y),
            builder.const(coefficient),
        )
    return result


def build_elementary_except(
    builder: CircuitBuilder,
    variables: list[int],
    omitted: int,
) -> list[int]:
    one = builder.const(1)
    zero = builder.const(0)
    elementary = [one]
    for i, variable in enumerate(variables):
        if i == omitted:
            continue
        old = elementary
        new = old + [zero]
        for k in range(1, len(new)):
            prior_same_degree = old[k] if k < len(old) else zero
            new[k] = builder.add(
                prior_same_degree,
                builder.mul(variable, old[k - 1]),
            )
        elementary = new
    return elementary


def build_certificate(m: int) -> tuple[CircuitBuilder, dict[str, int | list[int]]]:
    """Construct the full circuit identity for f=2*sum(w)+3*z-1."""
    assert m >= 1
    h0_coefficients = interpolate_reciprocal(m, -1)
    h1_coefficients = interpolate_reciprocal(m, 2)
    c0, c1 = verify_interpolation(m, h0_coefficients, h1_coefficients)

    builder = CircuitBuilder()
    w = [builder.var("w%d" % i) for i in range(m)]
    z = builder.var("z")
    y = w[0]
    for variable in w[1:]:
        y = builder.add(y, variable)

    h0 = build_horner(builder, h0_coefficients, y)
    h1 = build_horner(builder, h1_coefficients, y)
    difference = builder.add(h1, builder.mul(builder.const(-1), h0))
    h = builder.add(h0, builder.mul(z, difference))

    # A=(1-z)c0+zc1 and the z Boolean-ideal multiplier.
    coefficient_difference = builder.add(
        builder.const(c1), builder.mul(builder.const(-1), builder.const(c0))
    )
    a_factor = builder.add(
        builder.const(c0), builder.mul(z, coefficient_difference)
    )
    qz = builder.mul(builder.const(-3), difference)

    q_w: list[int] = []
    for i in range(m):
        elementary = build_elementary_except(builder, w, i)
        q = builder.const(0)
        for k in range(m + 1):
            y_minus_k = builder.add(y, builder.const(-k))
            recurrence_term = builder.mul(y_minus_k, q)
            if k == 0:
                correction = builder.const(0)
            else:
                correction = builder.mul(
                    builder.const(factorial(k)), elementary[k - 1]
                )
            q = builder.add(recurrence_term, correction)
        q_w.append(builder.mul(builder.const(-1), builder.mul(a_factor, q)))

    return builder, {"h": h, "qz": qz, "qw": q_w, "w": w, "z": z, "y": y}


def pconst(dimensions: int, value: int | Fraction) -> Poly:
    value = Fraction(value)
    return {} if value == 0 else {(0,) * dimensions: value}


def padd(left: Poly, right: Poly) -> Poly:
    out = dict(left)
    for monomial, coefficient in right.items():
        out[monomial] = out.get(monomial, Fraction(0)) + coefficient
        if out[monomial] == 0:
            del out[monomial]
    return out


def pscale(poly: Poly, scalar: Fraction) -> Poly:
    out = {monomial: scalar * coefficient for monomial, coefficient in poly.items()}
    return {monomial: value for monomial, value in out.items() if value}


def pmul(left: Poly, right: Poly) -> Poly:
    out: Poly = {}
    for a_monomial, a_coefficient in left.items():
        for b_monomial, b_coefficient in right.items():
            monomial = tuple(a + b for a, b in zip(a_monomial, b_monomial))
            out[monomial] = out.get(monomial, Fraction(0)) + a_coefficient * b_coefficient
            if out[monomial] == 0:
                del out[monomial]
    return out


def pvar(dimensions: int, index: int) -> Poly:
    monomial = [0] * dimensions
    monomial[index] = 1
    return {tuple(monomial): Fraction(1)}


def expand_circuit(builder: CircuitBuilder, output: int, m: int) -> Poly:
    dimensions = m + 1
    zero_exponent = (0,) * dimensions
    cache: list[Poly | None] = [None] * len(builder.nodes)

    def visit(gate: int) -> Poly:
        found = cache[gate]
        if found is not None:
            return found
        node = builder.nodes[gate]
        if node[0] == "const":
            value = node[1]
            result = {} if value == 0 else {zero_exponent: value}
        elif node[0] == "var":
            name = node[1]
            index = m if name == "z" else int(name[1:])
            result = pvar(dimensions, index)
        elif node[0] == "add":
            result = padd(visit(node[1]), visit(node[2]))
        elif node[0] == "mul":
            result = pmul(visit(node[1]), visit(node[2]))
        else:
            raise AssertionError(node)
        cache[gate] = result
        return result

    return visit(output)


def boolean_factor(poly_var: Poly) -> Poly:
    # This helper expects a single variable polynomial x.
    return padd(pmul(poly_var, poly_var), pscale(poly_var, Fraction(-1)))


def verify_generated_circuit(m: int) -> int:
    builder, outputs = build_certificate(m)
    h = expand_circuit(builder, outputs["h"], m)
    qz = expand_circuit(builder, outputs["qz"], m)
    q_w = [expand_circuit(builder, q, m) for q in outputs["qw"]]
    w = [expand_circuit(builder, v, m) for v in outputs["w"]]
    z = expand_circuit(builder, outputs["z"], m)
    y = expand_circuit(builder, outputs["y"], m)

    f = padd(padd(pscale(y, Fraction(2)), pscale(z, Fraction(3))), pconst(m + 1, -1))
    identity = pmul(f, h)
    identity = padd(identity, pmul(qz, boolean_factor(z)))
    for qi, wi in zip(q_w, w):
        identity = padd(identity, pmul(qi, boolean_factor(wi)))
    expected = pconst(m + 1, 1)
    assert identity == expected, (m, identity)

    # Adversarial point check is redundant with formal expansion, but exercises
    # the inverse interpretation at every Boolean assignment in this range.
    for assignment in product((0, 1), repeat=m + 1):
        values = dict(zip(range(m + 1), assignment))
        h_value = sum(
            coefficient
            * prod(values[i] ** exponent for i, exponent in enumerate(monomial))
            for monomial, coefficient in h.items()
        )
        y_value = sum(assignment[:m])
        z_value = assignment[m]
        f_value = 2 * y_value + 3 * z_value - 1
        assert f_value != 0
        assert h_value == Fraction(1, f_value)
    return len(builder.nodes)


def check_fermat_multiplier_failure() -> None:
    # Feasible equality x+y=1, represented by F=x+y-1.  The computable bound
    # B=(1+1+1)^2 is 9, and p=11>B. At a satisfying assignment G=0, so
    # G^(p-1)-1 is -1 mod p rather than zero.  The small power circuit alone
    # cannot be a sound infeasibility certificate.
    p = 11
    f_values = [x + y - 1 for x, y in product((0, 1), repeat=2)]
    g_values = [value * value for value in f_values]
    bound = (1 + 1 + 1) ** 2
    assert max(g_values) == 1 <= bound < p
    witness_index = f_values.index(0)
    g = g_values[witness_index]
    assert (pow(g, p - 1, p) - 1) % p == p - 1


def coefficient_bit_length(value: Fraction) -> int:
    return max(abs(value.numerator).bit_length(), value.denominator.bit_length())


def main() -> None:
    check_fermat_multiplier_failure()
    print("Fermat h-only candidate: feasible-instance counterexample reproduced")
    for m in range(1, 8):
        builder, _ = build_certificate(m)
        max_constant_bits = max(
            (
                coefficient_bit_length(node[1])
                for node in builder.nodes
                if node[0] == "const"
            ),
            default=0,
        )
        gates = verify_generated_circuit(m)
        print(
            "symmetric family m=%d: gates=%d, max rational-constant bits=%d, "
            "formal identity and cube inverse verified"
            % (m, gates, max_constant_bits)
        )
    print("all exact circuit-certificate checks passed")


if __name__ == "__main__":
    main()
