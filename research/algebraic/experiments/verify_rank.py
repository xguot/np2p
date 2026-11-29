from itertools import product

def sumsets(nums):
    s = {0}
    for x in nums:
        s |= {y + x for y in s}
    return s

# Fooling set construction
# Alice: A_j = {1, 2, 4, ..., 2^(k-1), w_j}, w_j = (j+1) * 2^(2k)
# Bob:   B_j = {c_j}, c_j = t - w_j, t = 2^(m+1)
# Claim: the submatrix M[j][j'] = f(A_j, B_j') is the identity.
m, k = 12, 3
J = 2 ** (m - 2 * k) - 1
t = 2 ** (m + 1)
A = [[2 ** i for i in range(k)] + [(j + 1) * 2 ** (2 * k)] for j in range(J)]
B = [[t - (j + 1) * 2 ** (2 * k)] for j in range(J)]
M = [[1 if t in sumsets(A[i] + B[j]) else 0 for j in range(J)] for i in range(J)]
mismatches = sum(M[i][j] != (1 if i == j else 0) for i in range(J) for j in range(J))
print("m =", m, "n =", k + 2, "J =", J)
print("submatrix is identity:", mismatches == 0, "(mismatches:", mismatches, ")")
print("rank >= J =", J, "= 2^(m - 2(n-2)) - 1")
