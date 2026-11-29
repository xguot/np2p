"""Scratch: exhaustive checks of the disjointness lemma and minimality.

Lemma under test: if A != B are n-multisets with s_m(A) = s_m(B) for
m = 1..n-1, then A and B are disjoint.

Reason: a shared value x cancels from every moment, so removing x from both
sides gives (n-1)-multisets agreeing on s_1..s_{n-1}; for a multiset of size
n-1 those moments determine it, forcing equality of the reduced multisets
and hence A = B.
"""

import itertools


def moments(vals, k):
    return tuple(sum(v ** m for v in vals) for m in range(1, k + 1))


def main():
    for n in range(2, 7):
        R = 14 if n <= 4 else 10
        seen = {}
        violations = 0
        collisions = 0
        for tup in itertools.combinations_with_replacement(range(R + 1), n):
            sig = moments(tup, n - 1)
            for other in seen.get(sig, ()):
                collisions += 1
                if set(other) & set(tup):
                    violations += 1
                    print("VIOLATION n=%d %s %s" % (n, other, tup))
            seen.setdefault(sig, []).append(tup)
        print("n=%d R=%d: %d distinct signatures, %d colliding pairs, %d shared-value pairs"
              % (n, R, len(seen), collisions, violations))

    # Minimality of the recorded pairs within a box.
    print()
    for n, pair in [(3, ((0, 4, 5), (1, 2, 6))),
                    (4, ((0, 6, 7, 13), (1, 3, 10, 12))),
                    (5, ((0, 4, 8, 16, 17), (1, 2, 10, 14, 18)))]:
        a, b = pair
        hi = max(max(a), max(b))
        for R in range(n, hi):
            found = None
            seen = {}
            for tup in itertools.combinations_with_replacement(range(R + 1), n):
                sig = moments(tup, n - 1)
                for other in seen.get(sig, ()):
                    found = (other, tup)
                    break
                seen.setdefault(sig, []).append(tup)
                if found:
                    break
            print("n=%d R=%d: first colliding pair within box: %s"
                  % (n, R, found))
            if found is None and R == hi - 1:
                print("   no pair with max element <= %d; recorded pair has max %d"
                      % (R, hi))
                break



if __name__ == "__main__":
    main()
