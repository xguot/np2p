"""Check the sign-split reformulation of signed subset sum.

Claim: choosing S from positives and Q from negatives with
sum(S) - sum(Q) = T is equivalent to the non-negative instance
A' = positives + abs(negatives), target T' = T + sum(abs(negatives)).
"""

import itertools
import random


def brute(a, T):
    n = len(a)
    for mask in range(1 << n):
        if sum(a[i] for i in range(n) if mask >> i & 1) == T:
            return True
    return False


def transform(a, T):
    pos = [x for x in a if x > 0]
    neg = [x for x in a if x < 0]
    nsum = sum(-x for x in neg)
    return pos + [-x for x in neg], T + nsum


random.seed(1)
for trial in range(200):
    n = random.randint(2, 8)
    a = [random.randint(-9, 9) for _ in range(n)]
    T = random.randint(-20, 20)
    A, Tp = transform(a, T)
    assert all(x >= 0 for x in A)
    assert brute(a, T) == brute(A, Tp), (a, T)
print("200 random signed instances: transformed non-negative instance agrees")

a = [3, 7, 12, 19, 24, 41, 55, 68]
pos = [x for x in a if x > 0]
neg = [x for x in a if x < 0]
print("all-positive input: pos side =", len(pos), "neg side =", len(neg))
