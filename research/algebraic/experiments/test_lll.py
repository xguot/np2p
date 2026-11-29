"""Test and implementation of LLL basis reduction for Subset Sum."""

import math
from fractions import Fraction


def dot(u, v):
    return sum(x * y for x, y in zip(u, v))


def gram_schmidt(B):
    """Compute Gram-Schmidt orthogonalization of basis B using Fractions."""
    n = len(B)
    dim = len(B[0])
    B_star = []
    mu = [[Fraction(0) for _ in range(n)] for _ in range(n)]

    for i in range(n):
        v = list(B[i])
        for j in range(i):
            denom = dot(B_star[j], B_star[j])
            if denom != 0:
                mu[i][j] = Fraction(dot(B[i], B_star[j]), denom)
            else:
                mu[i][j] = Fraction(0)
            v = [v[k] - mu[i][j] * B_star[j][k] for k in range(dim)]
        B_star.append(v)
        mu[i][i] = Fraction(1)

    return B_star, mu


def lll_reduction(basis, delta=Fraction(3, 4)):
    """Exact LLL reduction using rational arithmetic."""
    B = [list(map(Fraction, row)) for row in basis]
    n = len(B)
    dim = len(B[0])

    B_star, mu = gram_schmidt(B)
    k = 1

    while k < n:
        # Size reduction
        for j in range(k - 1, -1, -1):
            if abs(mu[k][j]) > Fraction(1, 2):
                c = round(float(mu[k][j]))
                c_frac = Fraction(c)
                B[k] = [B[k][idx] - c_frac * B[j][idx] for idx in range(dim)]
                B_star, mu = gram_schmidt(B)

        # Lovasz condition
        # ||B_star[k]||^2 >= (delta - mu[k][k-1]^2) * ||B_star[k-1]||^2
        lhs = dot(B_star[k], B_star[k])
        rhs = (delta - mu[k][k - 1] ** 2) * dot(B_star[k - 1], B_star[k - 1])

        if lhs >= rhs:
            k += 1
        else:
            # Swap B[k] and B[k-1]
            B[k], B[k - 1] = B[k - 1], B[k]
            B_star, mu = gram_schmidt(B)
            k = max(k - 1, 1)

    # Convert back to integers
    return [[int(round(float(x))) for x in row] for row in B]


if __name__ == "__main__":
    # Test LLL on a simple 3x3 lattice
    test_B = [
        [1, 1, 1],
        [-1, 0, 2],
        [3, 5, 6]
    ]
    red = lll_reduction(test_B)
    print("Reduced basis:")
    for row in red:
        print(row)
