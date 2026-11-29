"""Test LLL scaling for n = 20 and n = 25 across density range."""

import math
import random
import time
from verify_lattice_separation import solve_subset_sum_lattice
from harness import planted_instance

def sweep_n(n, m_list, trials=15):
    rng = random.Random(123)
    target_norm = math.sqrt(n)
    print(f"\n--- Dimension n = {n} (Target Norm = {target_norm:.2f}) ---")
    print(f"{'m':>3} {'Density d':>10} | {'Solved':>8} {'Rate':>7} | {'Shortest Norm':>14} | {'Regime':<20}")
    print("-" * 65)

    for m in m_list:
        d = n / m
        solved = 0
        norms = []
        for _ in range(trials):
            a, t, _ = planted_instance(n, m, rng)
            ok, mask, info = solve_subset_sum_lattice(a, t)
            if ok:
                solved += 1
            if 'norm' in info:
                norms.append(info['norm'])
            elif 'shortest_norm' in info:
                norms.append(info['shortest_norm'])
        rate = solved / trials * 100
        avg_norm = sum(norms) / len(norms) if norms else 0
        if rate >= 80:
            regime = "sample success >=80%"
        elif rate >= 20:
            regime = "sample success 20-80%"
        else:
            regime = "sample success <20%"
        print(f"{m:3d} {d:10.2f} | {solved:5d}/{trials} {rate:6.1f}% | {avg_norm:14.2f} | {regime:<20}", flush=True)

if __name__ == "__main__":
    # Test n = 16
    sweep_n(16, [40, 32, 24, 20, 18, 16, 14], trials=6)
    # Test n = 20
    sweep_n(20, [50, 40, 30, 24, 22, 20, 18], trials=6)
