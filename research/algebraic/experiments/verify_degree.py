from fractions import Fraction
from math import comb

for n in range(3, 9):
    h = [Fraction(1, k - (n + 1)) for k in range(n + 1)]
    c = [sum((-1) ** (k - j) * comb(k, j) * h[j] for j in range(k + 1)) for k in range(n + 1)]
    recon = all(sum(c[j] * comb(k, j) for j in range(k + 1)) == h[k] for k in range(n + 1))
    print(n, "c_n =", c[n], "degree=n:", c[n] != 0, "reconstructs 1/g on cube:", recon)
