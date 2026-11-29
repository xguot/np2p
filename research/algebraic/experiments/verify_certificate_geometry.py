"""Empirical and Theoretical Analysis of Certificate Geometry for Subset Sum.

Investigates Attack Line 4 from attack_prompt.md:
- Does the carry / residual energy landscape have a gradient toward the certificate?
- What is the radius of the basin of attraction around the planted solution x*?
- What is the density of strict local minima?
- Are the carry equations convex or non-convex over the hypercube?
"""

import random
from harness import planted_instance


def analyze_landscape(n, m, trials=50, rng=None):
    if rng is None:
        rng = random.Random(42)

    strict_local_min_count = {d: 0 for d in range(1, min(n, 6))}
    total_tested = {d: 0 for d in range(1, min(n, 6))}
    deceptive_flips = {d: 0 for d in range(1, min(n, 6))}
    basin_radius = []

    for _ in range(trials):
        a, t, mask = planted_instance(n, m, rng)
        x_star = tuple((mask >> i) & 1 for i in range(n))

        # Check basin of attraction around x_star:
        # Starting from Hamming distance 1, 2, 3... can greedy descent reach x_star?
        # A point x is in the basin of attraction if steepest descent from x terminates at x_star.

        # Test sample points at each distance d
        for d in range(1, min(n, 6)):
            # Sample up to 20 points at distance d
            for _ in range(20):
                # Pick d distinct indices to flip from x_star
                flip_indices = rng.sample(range(n), d)
                x = list(x_star)
                for idx in flip_indices:
                    x[idx] ^= 1

                curr_err = abs(t - sum(a[i] for i in range(n) if x[i]))

                # Check all 1-flip neighbors of x
                better_neighbors = []
                toward_star_better = False

                for i in range(n):
                    x_flip = list(x)
                    x_flip[i] ^= 1
                    err_flip = abs(t - sum(a[j] for j in range(n) if x_flip[j]))
                    if err_flip < curr_err:
                        better_neighbors.append((i, err_flip))
                        if i in flip_indices:
                            # This flip reduces Hamming distance to x_star
                            toward_star_better = True

                total_tested[d] += 1
                if len(better_neighbors) == 0:
                    # Strict local minimum!
                    strict_local_min_count[d] += 1
                elif not toward_star_better:
                    # Every improving flip moves AWAY from x_star! Deceptive landscape!
                    deceptive_flips[d] += 1

        # Measure radius of greedy basin:
        # For d = 1, test all n neighbors of x_star
        d1_reach = 0
        for i in range(n):
            x = list(x_star)
            x[i] ^= 1
            # At distance 1, the error is a[i] > 0.
            # Does flipping i back give error 0? Yes, obviously!
            # But what about distance 2?
            pass

        d2_success = 0
        d2_total = 0
        for i in range(n):
            for j in range(i + 1, n):
                x = list(x_star)
                x[i] ^= 1
                x[j] ^= 1
                # Error is |t - (t - (2x_i*-1)a_i - (2x_j*-1)a_j)| = |(2x_i*-1)a_i + (2x_j*-1)a_j|
                # Does steepest descent from x reach x_star?
                curr = list(x)
                c_err = abs(t - sum(a[k] for k in range(n) if curr[k]))
                while c_err > 0:
                    best_step_err = c_err
                    best_step = -1
                    for k in range(n):
                        nxt = list(curr)
                        nxt[k] ^= 1
                        nxt_err = abs(t - sum(a[idx] for idx in range(n) if nxt[idx]))
                        if nxt_err < best_step_err:
                            best_step_err = nxt_err
                            best_step = k
                    if best_step == -1:
                        break
                    curr[best_step] ^= 1
                    c_err = best_step_err
                if tuple(curr) == x_star:
                    d2_success += 1
                d2_total += 1
                if d2_total >= 30:
                    break
            if d2_total >= 30:
                break
        basin_radius.append(d2_success / max(d2_total, 1))

    print(f"Results for n = m = {n} ({trials} instances):")
    print(f"  Basin recovery rate from distance 2: {sum(basin_radius)/len(basin_radius)*100:.1f}%")
    for d in range(1, min(n, 6)):
        local_min_pct = strict_local_min_count[d] / max(total_tested[d], 1) * 100
        deceptive_pct = deceptive_flips[d] / max(total_tested[d], 1) * 100
        print(f"  Distance d={d}: strict local min = {local_min_pct:5.1f}%, deceptive steps = {deceptive_pct:5.1f}%")


if __name__ == "__main__":
    for n in [12, 16, 20]:
        analyze_landscape(n, n, trials=25)
        print()
