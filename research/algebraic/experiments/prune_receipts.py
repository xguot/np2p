"""Receipts for the five prune notes returned by the v4 search agent.

Each check verifies the claimed death mechanism with a concrete witness.
"""

from itertools import combinations


def subset_sums(a):
    sums = {0}
    for x in a:
        sums |= {s + x for s in list(sums)}
    return sums


def check_snf_gcd():
    # Unconstrained divisibility: gcd(2,3)=1 divides every t, so t=1 and
    # t=2 look identical over Z, but only t=2 has a 0/1 solution.
    import math
    a = [2, 3]
    g = math.gcd(*a)
    for t in (1, 2):
        z_feasible = (t % g == 0)
        exact = t in subset_sums(a)
        print(f"  a={a}, t={t}: gcd-feasible={z_feasible}, exact={exact}")


def check_mod_filter():
    # Residue filter false positive: sums mod 7 hit 8 mod 7 = 1, but no
    # subset of {3,3,3,1} sums to exactly 8.
    a, t, p = [3, 3, 3, 1], 8, 7
    sums = subset_sums(a)
    hits = {s % p for s in sums}
    print(f"  a={a}, t={t}, p={p}: t mod p={t % p} in hits={t % p in hits}, "
          f"exact={t in sums}")


def check_dft_aliasing():
    # Coefficient extraction with N=6 wraps z^8 onto z^2, so the DFT
    # reports a false coefficient for t=2 in a=[5,3].
    import cmath
    from math import prod
    a, t, N = [5, 3], 2, 6
    sums = subset_sums(a)
    omega = cmath.exp(2j * cmath.pi / N)
    c = sum(prod(1 + omega ** (k * x) for x in a)
            * omega ** (-k * t) for k in range(N)) / N
    print(f"  a={a}, t={t}, N={N}: DFT coefficient ~ {c.real:.6f}, "
          f"exact={t in sums}")
    print(f"  (aliased source: subset {{5,3}} sums to 8 = 2 mod {N})")


if __name__ == "__main__":
    print("1. SNF/gcd death")
    check_snf_gcd()
    print("2. Residue filter death")
    check_mod_filter()
    print("3. Root-of-unity death")
    check_dft_aliasing()
