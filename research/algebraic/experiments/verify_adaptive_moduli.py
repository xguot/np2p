"""Check the adaptive-modulus adversary construction.

Session 20261129T135512Z-adaptive-moduli-do-not-rescue-residue-views.

For each adaptive strategy below, this script
1. runs the strategy on the base instance I = ((1,0,...,0), 1), recording the
   moduli and coordinate sets it actually emits;
2. builds L = lcm of the moduli applied to coordinate 1, and the adversary
   I' = ((1+L,0,...,0), 1);
3. re-runs the strategy on I' and checks the transcript is identical;
4. checks the answers differ at t = 1;
5. checks bitlength(L) <= the total bit length of the emitted moduli.

It also checks the sharpness direction: a raw-value-dependent modulus makes the
transcripts diverge, and a raw weight span separates the pair.

Exact integer arithmetic. This is a bug check on the construction, not the
proof; the proof is in notes/adaptive-moduli-barrier.md.
"""

from math import lcm

MAX_ROUNDS = 12

# Index of the coefficient the proof perturbs. The proof writes it as a_1
# (1-indexed); in this zero-indexed code it is position 0. Mixing the two
# conventions silently breaks the construction, so it is named once here.
MODIFIED = 0


def subset_sums(values):
    reached = {0}
    for value in values:
        reached |= {s + value for s in reached}
    return reached


def transcript(strategy, items, target):
    """Run a residue-adaptive strategy; return its emitted rounds.

    `strategy(history)` receives the list of (modulus, coordinate set, values)
    already returned and must return (modulus, coordinate set) or None to stop.
    """
    history = []
    for _ in range(MAX_ROUNDS):
        step = strategy(history)
        if step is None:
            break
        modulus, coords = step
        assert modulus >= 2, modulus
        coords = tuple(coords)
        values = tuple(items[i] % modulus for i in coords)
        target_residue = target % modulus
        history.append((modulus, coords, values, target_residue))
    return history


def adversary_lcm(hist):
    """lcm of the moduli under which the perturbed coefficient was inspected."""
    moduli = [modulus for modulus, coords, _, _ in hist if MODIFIED in coords]
    return lcm(*moduli) if moduli else 1


def transcripts_match(h1, h2):
    if len(h1) != len(h2):
        return False
    return all(a == b for a, b in zip(h1, h2))


def check_strategy(name, strategy, n=5):
    items = tuple(1 if i == MODIFIED else 0 for i in range(n))
    target = 1
    hist = transcript(strategy, items, target)
    L = adversary_lcm(hist)
    other = tuple((1 + L) if i == MODIFIED else 0 for i in range(n))

    assert transcripts_match(hist, transcript(strategy, other, target)), \
        (name, "transcript diverged")

    here, there = subset_sums(items), subset_sums(other)
    assert target in here, (name, "base must be feasible")
    assert target not in there, (name, "adversary must be infeasible")

    spent = sum(modulus.bit_length() for modulus, _, _, _ in hist)
    assert L.bit_length() <= spent, (name, L.bit_length(), spent)
    print("  %-34s rounds=%2d L=%d bits=%2d<=%2d  answers YES/NO"
          % (name, len(hist), L, L.bit_length(), spent))
    return hist, L


def check_all_strategies():
    def fixed_primes(history):
        primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
        k = len(history)
        if k >= 6:
            return None
        return primes[k], range(5)

    def answer_dependent(history):
        # Choose the next modulus from the residues already seen. This is the
        # adaptivity the barrier must absorb.
        if not history:
            return 2, (0, 1, 2, 3, 4)
        accumulator = 0
        for modulus, _, values, target_residue in history:
            accumulator = (accumulator + sum(values) + target_residue) % 7
        table = (3, 5, 7, 11, 13, 17, 19)
        k = len(history)
        if k >= 5:
            return None
        return table[(accumulator + k) % len(table)], range(5)

    def coordinate_one_only(history):
        if len(history) >= 4:
            return None
        return (2, 3, 5, 7)[len(history)], (MODIFIED,)

    def per_coordinate(history):
        # Different modulus for each coordinate, changing every round. Note
        # that this inspects the perturbed coefficient in exactly one round,
        # so L is that single modulus.
        if len(history) >= 5:
            return None
        round_index = len(history)
        coordinate = round_index % 5
        return (5, 7, 11, 13, 17)[round_index], (coordinate,)

    def primes_only_on_index_one(history):
        # Early rounds skip the perturbed coefficient entirely, then inspect it.
        if len(history) >= 5:
            return None
        if len(history) < 2:
            return (7, 11)[len(history)], (2, 3)
        return (5, 3, 2)[len(history) - 2], range(5)

    def single_round(history):
        # Only ever inspects the perturbed coefficient, once, under modulus 13.
        if history:
            return None
        return 13, (MODIFIED,)

    def squared_moduli(history):
        if len(history) >= 4:
            return None
        return (4, 9, 25, 49)[len(history)], range(5)

    strategies = [
        ("fixed primes, all coordinates", fixed_primes),
        ("answer-dependent modulus", answer_dependent),
        ("perturbed coefficient only", coordinate_one_only),
        ("per-coordinate moduli", per_coordinate),
        ("skips perturbed then inspects", primes_only_on_index_one),
        ("composite moduli 4,9,25,49", squared_moduli),
        ("single round, modulus 13", single_round),
    ]
    for name, strategy in strategies:
        check_strategy(name, strategy)


def check_never_inspected():
    """If the perturbed coefficient is never inspected, L = 1 still separates."""
    def avoid_modified(history):
        if len(history) >= 3:
            return None
        others = tuple(i for i in range(5) if i != MODIFIED)
        return (2, 3, 5)[len(history)], others

    items = tuple(1 if i == MODIFIED else 0 for i in range(5))
    hist = transcript(avoid_modified, items, 1)
    assert adversary_lcm(hist) == 1
    other = tuple(2 if i == MODIFIED else 0 for i in range(5))
    assert transcripts_match(hist, transcript(avoid_modified, other, 1))
    assert 1 in subset_sums(items) and 1 not in subset_sums(other)
    print("  perturbed coefficient never inspected: L=1, (1,0..) vs (2,0..) separates")


def check_value_dependent_diverges():
    """A raw-value modulus breaks the construction, as the note states."""
    items = tuple(1 if i == MODIFIED else 0 for i in range(5))

    def value_dependent(history):
        # p = a_1 + 3, which requires reading the raw coefficient.
        if history:
            return None
        return items[MODIFIED] + 3, tuple(range(5))

    hist = transcript(value_dependent, items, 1)
    L = adversary_lcm(hist)
    other = tuple((1 + L) if i == MODIFIED else 0 for i in range(5))

    def value_dependent_other(history):
        if history:
            return None
        return other[MODIFIED] + 3, tuple(range(5))

    hist_other = transcript(value_dependent_other, other, 1)
    modulus_here = hist[0][0]
    modulus_there = hist_other[0][0]
    assert modulus_here != modulus_there, (modulus_here, modulus_there)
    print("  value-dependent modulus: %d versus %d, transcripts diverge as stated"
          % (modulus_here, modulus_there))

    span_here = sum(max(0, x) for x in items)
    span_there = sum(max(0, x) for x in other)
    assert span_here != span_there
    print("  raw weight span separates the pair: %d versus %d" % (span_here, span_there))


def check_bit_bound():
    """bitlength(lcm) <= sum of bitlengths, exhaustively on small moduli sets."""
    from itertools import combinations_with_replacement
    pool = (2, 3, 4, 5, 7, 9, 11, 13, 16, 25, 49, 121)
    checked = 0
    for size in range(1, 5):
        for chosen in combinations_with_replacement(pool, size):
            bound = sum(p.bit_length() for p in chosen)
            assert lcm(*chosen).bit_length() <= bound, chosen
            checked += 1
    print("  bit-length bound holds for %d modulus sets" % checked)


def main():
    print("adversary construction, adaptive strategies:")
    check_all_strategies()
    check_never_inspected()
    print("sharpness:")
    check_value_dependent_diverges()
    print("accounting:")
    check_bit_bound()
    print("all adaptive-moduli checks passed")


if __name__ == "__main__":
    main()
