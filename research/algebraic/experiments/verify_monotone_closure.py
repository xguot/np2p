from itertools import product

def f(a, t):
    n = len(a)
    return int(any(sum(a[i] for i in range(n) if mask >> i & 1) == t
                   for mask in range(1 << n)))

# Non-monotonicity witness: a <= a' pointwise, f flips from 1 to 0
a, ap, t0 = (2, 2), (3, 3), 4
print("f(2,2), t=4 ->", f(a, t0), " f(3,3), t=4 ->", f(ap, t0),
      " (monotone would need 1 <= 0)")

n, mb = 3, 3
instances = list(product(range(2 ** mb), repeat=n))

fail_down, fail_up = [], []
for t in range(24):
    for inst in instances:
        down = max(f(x, t) for x in instances if all(x[i] <= inst[i] for i in range(n)))
        want_down = 1 if sum(inst) >= t else 0
        if down != want_down:
            fail_down.append((t, inst))
        up = max(f(x, t) for x in instances if all(x[i] >= inst[i] for i in range(n)))
        want_up = 0
        for mask in range(1 << n):
            s = sum(inst[i] for i in range(n) if mask >> i & 1)
            if s <= t <= bin(mask).count("1") * ((1 << mb) - 1):
                want_up = 1
                break
        if up != want_up:
            fail_up.append((t, inst))

print("monotone closure == [sum_i a_i >= t]:", len(fail_down) == 0,
      "(failures:", len(fail_down), ")")
print("anti-monotone closure == [exists S: sum_S a <= t <= |S|(2^m-1)]:",
      len(fail_up) == 0, "(failures:", len(fail_up), ")")
