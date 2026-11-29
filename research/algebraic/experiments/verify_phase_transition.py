"""Sample solver behavior over a small (n, m, density) grid.

Systematically maps the exact computational complexity across the (n, m, d) parameter space:
- n from 8 to 24
- m from 4 to 32
- Density d = n / m

Measures:
1. Value DP state count
2. Exact sum-state DP peak state count
3. CJLOSS Lattice solver success rate
4. Direct Affine CVP success rate
5. Finite measurements that cannot identify a complexity boundary or establish
   an exponential hard core.
"""

import math
import random
import time
from harness import planted_instance
from carry_dag_demo import value_dp
from verify_sufficiency import sum_carry_dag
from verify_lattice_separation import solve_subset_sum_lattice
from verify_cvp_frontier import solve_subset_sum_cvp


def scan_phase_transition():
    print("=" * 85)
    print("SAMPLED SUBSET SUM SOLVER BEHAVIOR (NO COMPLEXITY BOUNDARY CLAIM)")
    print("=" * 85)

    rng = random.Random(42)
    # Test grid of (n, m)
    grid = [
        # Region 1: Pseudo-polynomial frontier (m small, m <= log2(n) or moderate)
        (12, 4, "Pseudo-Poly (m small)"),
        (16, 4, "Pseudo-Poly (m small)"),
        (20, 5, "Pseudo-Poly (m small)"),
        (24, 5, "Pseudo-Poly (m small)"),

        # Region 2: Low-density lattice frontier (d <= 0.60, m large)
        (12, 30, "Lattice Frontier (d <= 0.5)"),
        (16, 36, "Lattice Frontier (d <= 0.5)"),
        (20, 45, "Lattice Frontier (d <= 0.5)"),

        # Region 3: The Transition zone (d ~ 0.70 - 0.90)
        (12, 16, "Transition Zone (d ~ 0.75)"),
        (16, 20, "Transition Zone (d ~ 0.80)"),
        (20, 24, "Transition Zone (d ~ 0.83)"),

        # Region 4: The Exponential Hard Core (d ~ 1.0 - 1.2, n ~ m)
        (12, 12, "Hard Core (n ~ m)"),
        (16, 16, "Hard Core (n ~ m)"),
        (20, 20, "Hard Core (n ~ m)"),
        (24, 24, "Hard Core (n ~ m)"),
    ]

    trials = 5
    print(f"{'n':>3} {'m':>3} {'d':>5} | {'Value DP':>12} {'Sum DP':>10} | {'Lattice LLL':>12} {'Affine CVP':>12} | {'Regime Classification':<25}", flush=True)
    print("-" * 87, flush=True)

    for n, m, label in grid:
        d = n / m
        vdp_states = []
        sum_dp_states = []
        lll_solved = 0
        cvp_solved = 0

        for _ in range(trials):
            a, t, _ = planted_instance(n, m, rng)

            # Value DP states (skip when m > 18 to prevent allocating gigabytes of RAM)
            if m <= 18 and t <= 2 * 10**6:
                vc, _ = value_dp(a, t)
                vdp_states.append(vc)
            else:
                vdp_states.append(float('inf'))

            # Sum DP states (capped at small n/m)
            if n <= 16 and m <= 20:
                sc, _ = sum_carry_dag(a, t)
                sum_dp_states.append(max(sc))
            else:
                sum_dp_states.append(float('inf'))

            # Lattice LLL
            ok_lll, _, _ = solve_subset_sum_lattice(a, t)
            if ok_lll:
                lll_solved += 1

            # Affine CVP
            ok_cvp, _, _ = solve_subset_sum_cvp(a, t)
            if ok_cvp:
                cvp_solved += 1

        vdp_str = f"{sum(vdp_states)/len(vdp_states):12.0f}" if float('inf') not in vdp_states else "not run (size cap)"
        sum_str = f"{sum(sum_dp_states)/len(sum_dp_states):10.0f}" if float('inf') not in sum_dp_states else "not run (size cap)"
        lll_rate = lll_solved / trials * 100
        cvp_rate = cvp_solved / trials * 100

        # Classification
        if float('inf') not in vdp_states and (sum(vdp_states)/len(vdp_states)) < 1000:
            classification = "Value DP manageable in sample"
        elif lll_rate >= 80 or cvp_rate >= 80:
            classification = f"LLL/CVP sample success {max(lll_rate, cvp_rate):.0f}%"
        else:
            classification = "No method succeeded often in sample"

        print(f"{n:3d} {m:3d} {d:5.2f} | {vdp_str:>12} {sum_str:>10} | {lll_rate:11.0f}% {cvp_rate:11.0f}% | {classification:<25}", flush=True)

    print("=" * 85)


if __name__ == "__main__":
    scan_phase_transition()
