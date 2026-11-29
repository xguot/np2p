"""Scratch: exact size and degree of the Prouhet-Thue-Morse pair."""

PC = lambda x: bin(x).count("1")


def mom(v, k):
    return [sum(x ** m for x in v) for m in range(0, k + 1)]


def sums(v):
    s = {0}
    for x in v:
        s |= {y + x for y in s}
    return s


print("k  total range  |A|   |B|   agree s_0..s_k  s_{k+1} differs  1 in A,B")
for k in range(0, 7):
    rng = 1 << (k + 1)
    a = [j for j in range(rng) if PC(j) % 2 == 0]
    b = [j for j in range(rng) if PC(j) % 2 == 1]
    agree = mom(a, k) == mom(b, k)
    sharp = sum(x ** (k + 1) for x in a) != sum(x ** (k + 1) for x in b)
    sa, sb = sums(a), sums(b)
    print("%d   %2d          %3d   %3d   %-14s %-16s %s / %s"
          % (k, rng, len(a), len(b), agree, sharp, 1 in sa, 1 in sb))
print()
print("So instances have size n = 2^k, and they agree on s_0..s_k.")
print("Degree budget reached by PTE at size n: k = log2(n).")
