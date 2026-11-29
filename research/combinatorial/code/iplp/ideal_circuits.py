"""Compositional Boolean-ideal circuit transformations and certified multipliers.

Candidate-side research code. The trusted evaluator, verifier, and
reference solver never import this module.

Provides:
1. F2Circuit and ZCircuit DAGs with hash-consing, variable-cone tracking,
   and syntactic multilinearity detection.
2. Cone-gated symbolic division modulo (x_i^2 - x_i) over F_2.
3. Gatewise idempotence compilers (over F_2 and Z) and exact Tseitin-to-Input
   Projection from extended-variable ideal refutations to input-only Q_i(x).
4. IdealProofTrace: deterministic local-trace calculus over F_2 with zero PIT.
5. BitSliceBuilder & CertifiedBitAlgebra: O(M)-gate proofs of IsZero(A+B),
   addition congruence, associativity, complementary literal cancellation,
   and constant cancellation.
6. build_bip_predicate_circuit, find_exact_farkas_multipliers, and
   compile_farkas_ideal_certificate.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd, lcm

from .model import LPInstance
from .solvers import ExactSimplexSolver


# ---------------------------------------------------------------------------
# Exact small-polynomial helpers (for O(1)-arity local lemmas & small checks)
# ---------------------------------------------------------------------------

def _f2_poly_add(a: dict[tuple[int, ...], int],
                 b: dict[tuple[int, ...], int]) -> dict[tuple[int, ...], int]:
    out = dict(a)
    for exp, coeff in b.items():
        val = out.get(exp, 0) ^ (coeff & 1)
        if val:
            out[exp] = val
        else:
            out.pop(exp, None)
    return out


def _f2_poly_mul(a: dict[tuple[int, ...], int],
                 b: dict[tuple[int, ...], int]) -> dict[tuple[int, ...], int]:
    out: dict[tuple[int, ...], int] = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            if (ca & cb & 1) == 0:
                continue
            exp = tuple(x + y for x, y in zip(ea, eb))
            val = out.get(exp, 0) ^ 1
            if val:
                out[exp] = 1
            else:
                out.pop(exp, None)
    return out


def _z_poly_add(a: dict[tuple[int, ...], int],
                b: dict[tuple[int, ...], int],
                sign: int = 1) -> dict[tuple[int, ...], int]:
    out = dict(a)
    for exp, coeff in b.items():
        val = out.get(exp, 0) + sign * coeff
        if val:
            out[exp] = val
        else:
            out.pop(exp, None)
    return out


def _z_poly_mul(a: dict[tuple[int, ...], int],
                b: dict[tuple[int, ...], int]) -> dict[tuple[int, ...], int]:
    out: dict[tuple[int, ...], int] = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            exp = tuple(x + y for x, y in zip(ea, eb))
            val = out.get(exp, 0) + ca * cb
            if val:
                out[exp] = val
            else:
                out.pop(exp, None)
    return out


# ---------------------------------------------------------------------------
# Arithmetic Circuit DAGs over F_2 and Z with Tseitin gates & cones
# ---------------------------------------------------------------------------

class F2Circuit:
    """Hash-consed arithmetic circuit DAG over F_2 with Boolean Tseitin gates."""

    def __init__(self, num_inputs: int) -> None:
        self.num_inputs = num_inputs
        self.nodes: list[tuple] = []
        self._intern: dict[tuple, int] = {}
        self._cones: dict[int, frozenset[int]] = {}
        self._multilinear: dict[int, bool] = {}
        self.zero = self._push(("const", 0))
        self.one = self._push(("const", 1))
        self.inputs = [self._push(("var", i)) for i in range(num_inputs)]
        self.gates: list[tuple[str, tuple[int, ...], int, int]] = []
        self.gate_var_index: dict[int, int] = {}
        self._gate_intern: dict[tuple[str, tuple[int, ...]], tuple[int, int]] = {}
        self._next_var = num_inputs

    def _push(self, spec: tuple) -> int:
        if spec in self._intern:
            return self._intern[spec]
        idx = len(self.nodes)
        self.nodes.append(spec)
        self._intern[spec] = idx
        return idx

    def const(self, value: int) -> int:
        return self.one if (value & 1) else self.zero

    def var(self, index: int) -> int:
        return self.inputs[index]

    def new_gate_var(self, op: str, wire_parents: tuple[int, ...],
                     sem_parents: tuple[int, ...]) -> tuple[int, int]:
        """Register a Tseitin gate wire and its semantic F_2 polynomial."""
        if op in ("xor", "and", "or") and wire_parents[0] > wire_parents[1]:
            wire_parents = (wire_parents[1], wire_parents[0])
            sem_parents = (sem_parents[1], sem_parents[0])
        key = (op, wire_parents)
        if key in self._gate_intern:
            return self._gate_intern[key]
        gid = len(self.gates)
        v_idx = self._next_var
        self._next_var += 1
        wire = self._push(("var", v_idx))
        if op == "not":
            sem = self.add(self.one, sem_parents[0])
        elif op == "xor":
            sem = self.add(sem_parents[0], sem_parents[1])
        elif op == "and":
            sem = self.mul(sem_parents[0], sem_parents[1])
        elif op == "or":
            a, b = sem_parents
            sem = self.add(self.add(a, b), self.mul(a, b))
        else:
            raise ValueError(f"unsupported Boolean op {op!r}")
        self.gates.append((op, wire_parents, wire, sem))
        self.gate_var_index[v_idx] = gid
        self._gate_intern[key] = (wire, sem)
        return wire, sem

    def semantic_of(self, node: int) -> int:
        """Return semantic input-only expression if node is a gate var, else node."""
        spec = self.nodes[node]
        if spec[0] == "var" and spec[1] >= self.num_inputs:
            return self.gates[self.gate_var_index[spec[1]]][3]
        return node

    def add(self, a: int, b: int) -> int:
        if a == self.zero:
            return b
        if b == self.zero:
            return a
        if a == b:
            return self.zero
        if a > b:
            a, b = b, a
        return self._push(("add", a, b))

    def mul(self, a: int, b: int) -> int:
        if a == self.zero or b == self.zero:
            return self.zero
        if a == self.one:
            return b
        if b == self.one:
            return a
        if a > b:
            a, b = b, a
        return self._push(("mul", a, b))

    def add_many(self, terms) -> int:
        acc = self.zero
        for t in terms:
            acc = self.add(acc, t)
        return acc

    def _ensure_cone_info(self, node: int) -> None:
        if node in self._cones:
            return
        stack: list[tuple[int, bool]] = [(node, False)]
        while stack:
            cur, expanded = stack.pop()
            if cur in self._cones:
                continue
            spec = self.nodes[cur]
            kind = spec[0]
            if kind == "const":
                self._cones[cur] = frozenset()
                self._multilinear[cur] = True
            elif kind == "var":
                self._cones[cur] = frozenset((spec[1],))
                self._multilinear[cur] = True
            elif expanded:
                a, b = spec[1], spec[2]
                ca, cb = self._cones[a], self._cones[b]
                self._cones[cur] = ca | cb
                if kind == "add":
                    self._multilinear[cur] = self._multilinear[a] and self._multilinear[b]
                else:
                    self._multilinear[cur] = (
                        self._multilinear[a] and self._multilinear[b] and ca.isdisjoint(cb)
                    )
            else:
                stack.append((cur, True))
                if spec[2] not in self._cones:
                    stack.append((spec[2], False))
                if spec[1] not in self._cones:
                    stack.append((spec[1], False))

    def cone(self, node: int) -> frozenset[int]:
        self._ensure_cone_info(node)
        return self._cones[node]

    def is_multilinear(self, node: int) -> bool:
        self._ensure_cone_info(node)
        return self._multilinear[node]

    def reachable(self, roots: list[int]) -> list[int]:
        seen: set[int] = set()
        order: list[int] = []
        for r in roots:
            stack = [(r, False)]
            while stack:
                cur, expanded = stack.pop()
                if cur in seen:
                    continue
                if expanded:
                    seen.add(cur)
                    order.append(cur)
                    continue
                spec = self.nodes[cur]
                stack.append((cur, True))
                if spec[0] in ("add", "mul"):
                    if spec[2] not in seen:
                        stack.append((spec[2], False))
                    if spec[1] not in seen:
                        stack.append((spec[1], False))
        return order

    def gate_count(self, roots: list[int]) -> int:
        return sum(
            1 for nid in self.reachable(roots)
            if self.nodes[nid][0] in ("add", "mul")
        )

    def gate_equation_node(self, gid: int) -> int:
        op, parents, wire, _ = self.gates[gid]
        if op == "not":
            rhs = self.add(self.one, parents[0])
        elif op == "xor":
            rhs = self.add(parents[0], parents[1])
        elif op == "and":
            rhs = self.mul(parents[0], parents[1])
        else:
            rhs = self.add(self.add(parents[0], parents[1]),
                           self.mul(parents[0], parents[1]))
        return self.add(wire, rhs)

    def bool_gen_node(self, var_idx: int) -> int:
        v = self._intern[("var", var_idx)]
        return self.add(self.mul(v, v), v)

    def substitute(self, node: int, mapping: dict[int, int],
                   cache: dict[int, int] | None = None) -> int:
        """Substitute var_idx -> node_id in topological order using `cache`."""
        if cache is None:
            cache = {}
        if node in cache:
            return cache[node]
        stack: list[tuple[int, bool]] = [(node, False)]
        while stack:
            cur, expanded = stack.pop()
            if cur in cache:
                continue
            spec = self.nodes[cur]
            kind = spec[0]
            if kind == "const":
                cache[cur] = cur
                continue
            if kind == "var":
                cache[cur] = mapping.get(spec[1], cur)
                continue
            if expanded:
                a = cache[spec[1]]
                b = cache[spec[2]]
                cache[cur] = self.add(a, b) if kind == "add" else self.mul(a, b)
                continue
            stack.append((cur, True))
            if spec[2] not in cache:
                stack.append((spec[2], False))
            if spec[1] not in cache:
                stack.append((spec[1], False))
        return cache[node]

    def evaluate(self, node: int, assignment: dict[int, int]) -> int:
        cache: dict[int, int] = {}
        for nid in self.reachable([node]):
            spec = self.nodes[nid]
            kind = spec[0]
            if kind == "const":
                cache[nid] = spec[1]
            elif kind == "var":
                cache[nid] = assignment[spec[1]] & 1
            elif kind == "add":
                cache[nid] = cache[spec[1]] ^ cache[spec[2]]
            else:
                cache[nid] = cache[spec[1]] & cache[spec[2]]
        return cache[node]

    def expand_poly(self, node: int, total_vars: int | None = None
                    ) -> dict[tuple[int, ...], int]:
        """Exact polynomial expansion over F_2 (for small verification checks)."""
        nvars = total_vars if total_vars is not None else self._next_var
        zero_exp = (0,) * nvars
        cache: dict[int, dict[tuple[int, ...], int]] = {}
        for nid in self.reachable([node]):
            spec = self.nodes[nid]
            kind = spec[0]
            if kind == "const":
                cache[nid] = {} if spec[1] == 0 else {zero_exp: 1}
            elif kind == "var":
                exp = [0] * nvars
                exp[spec[1]] = 1
                cache[nid] = {tuple(exp): 1}
            elif kind == "add":
                cache[nid] = _f2_poly_add(cache[spec[1]], cache[spec[2]])
            else:
                cache[nid] = _f2_poly_mul(cache[spec[1]], cache[spec[2]])
        return cache[node]


class ZCircuit:
    """Hash-consed arithmetic circuit DAG over Z with Boolean gates."""

    def __init__(self, num_inputs: int) -> None:
        self.num_inputs = num_inputs
        self.nodes: list[tuple] = []
        self._intern: dict[tuple, int] = {}
        self._cones: list[frozenset[int]] = []
        self._multilinear: list[bool] = []
        self.zero = self._push(("const", 0), frozenset(), True)
        self.one = self._push(("const", 1), frozenset(), True)
        self.neg_one = self._push(("const", -1), frozenset(), True)
        self.inputs = [
            self._push(("var", i), frozenset((i,)), True)
            for i in range(num_inputs)
        ]
        self.gates: list[tuple[str, tuple[int, ...], int, int]] = []
        self.gate_var_index: dict[int, int] = {}
        self._gate_intern: dict[tuple[str, tuple[int, ...]], tuple[int, int]] = {}
        self._next_var = num_inputs

    def _push(self, spec: tuple, cone: frozenset[int], ml: bool) -> int:
        if spec in self._intern:
            return self._intern[spec]
        idx = len(self.nodes)
        self.nodes.append(spec)
        self._cones.append(cone)
        self._multilinear.append(ml)
        self._intern[spec] = idx
        return idx

    def const(self, value: int) -> int:
        return self._push(("const", int(value)), frozenset(), True)

    def var(self, index: int) -> int:
        return self.inputs[index]

    def add(self, a: int, b: int) -> int:
        if a == self.zero:
            return b
        if b == self.zero:
            return a
        sa, sb = self.nodes[a], self.nodes[b]
        if sa[0] == "const" and sb[0] == "const":
            return self.const(sa[1] + sb[1])
        if a > b:
            a, b = b, a
        return self._push(
            ("add", a, b),
            self._cones[a] | self._cones[b],
            self._multilinear[a] and self._multilinear[b],
        )

    def sub(self, a: int, b: int) -> int:
        if b == self.zero:
            return a
        return self.add(a, self.mul(self.neg_one, b))

    def mul(self, a: int, b: int) -> int:
        if a == self.zero or b == self.zero:
            return self.zero
        if a == self.one:
            return b
        if b == self.one:
            return a
        sa, sb = self.nodes[a], self.nodes[b]
        if sa[0] == "const" and sb[0] == "const":
            return self.const(sa[1] * sb[1])
        if a > b:
            a, b = b, a
        ca, cb = self._cones[a], self._cones[b]
        return self._push(
            ("mul", a, b),
            ca | cb,
            self._multilinear[a] and self._multilinear[b] and ca.isdisjoint(cb),
        )

    def new_gate_var(self, op: str, wire_parents: tuple[int, ...],
                     sem_parents: tuple[int, ...]) -> tuple[int, int]:
        gid = len(self.gates)
        v_idx = self._next_var
        self._next_var += 1
        wire = self._push(("var", v_idx), frozenset((v_idx,)), True)
        if op == "not":
            sem = self.sub(self.one, sem_parents[0])
        elif op == "and":
            sem = self.mul(sem_parents[0], sem_parents[1])
        elif op == "or":
            a, b = sem_parents
            sem = self.sub(self.add(a, b), self.mul(a, b))
        elif op == "xor":
            a, b = sem_parents
            sem = self.sub(self.add(a, b), self.mul(self.const(2), self.mul(a, b)))
        else:
            raise ValueError(f"unsupported Boolean op {op!r}")
        self.gates.append((op, wire_parents, wire, sem))
        self.gate_var_index[v_idx] = gid
        return wire, sem

    def reachable(self, roots: list[int]) -> list[int]:
        seen: set[int] = set()
        order: list[int] = []
        for r in roots:
            stack = [(r, False)]
            while stack:
                cur, expanded = stack.pop()
                if cur in seen:
                    continue
                if expanded:
                    seen.add(cur)
                    order.append(cur)
                    continue
                spec = self.nodes[cur]
                stack.append((cur, True))
                if spec[0] in ("add", "mul"):
                    if spec[2] not in seen:
                        stack.append((spec[2], False))
                    if spec[1] not in seen:
                        stack.append((spec[1], False))
        return order

    def substitute(self, node: int, mapping: dict[int, int]) -> int:
        cache: dict[int, int] = {}
        for nid in self.reachable([node]):
            spec = self.nodes[nid]
            kind = spec[0]
            if kind == "const":
                cache[nid] = nid
            elif kind == "var":
                cache[nid] = mapping.get(spec[1], nid)
            elif kind == "add":
                cache[nid] = self.add(cache[spec[1]], cache[spec[2]])
            else:
                cache[nid] = self.mul(cache[spec[1]], cache[spec[2]])
        return cache[node]

    def expand_poly(self, node: int, total_vars: int | None = None
                    ) -> dict[tuple[int, ...], int]:
        nvars = total_vars if total_vars is not None else self._next_var
        zero_exp = (0,) * nvars
        cache: dict[int, dict[tuple[int, ...], int]] = {}
        for nid in self.reachable([node]):
            spec = self.nodes[nid]
            kind = spec[0]
            if kind == "const":
                cache[nid] = {} if spec[1] == 0 else {zero_exp: spec[1]}
            elif kind == "var":
                exp = [0] * nvars
                exp[spec[1]] = 1
                cache[nid] = {tuple(exp): 1}
            elif kind == "add":
                cache[nid] = _z_poly_add(cache[spec[1]], cache[spec[2]])
            else:
                cache[nid] = _z_poly_mul(cache[spec[1]], cache[spec[2]])
        return cache[node]


# ---------------------------------------------------------------------------
# Gatewise Idempotence Compiler and Tseitin-to-Input Projection (F_2 and Z)
# ---------------------------------------------------------------------------

def _f2_ensure_idem(circuit: F2Circuit, node: int,
                    sem_idem: dict[int, dict[int, int]]) -> dict[int, int]:
    """Compute idempotence expansion of `node` with shared memoization."""
    if node in sem_idem:
        return sem_idem[node]
    stack: list[tuple[int, bool]] = [(node, False)]
    while stack:
        cur, expanded = stack.pop()
        if cur in sem_idem:
            continue
        spec = circuit.nodes[cur]
        kind = spec[0]
        if kind == "const":
            sem_idem[cur] = {}
            continue
        if kind == "var":
            v_idx = spec[1]
            if v_idx < circuit.num_inputs:
                sem_idem[cur] = {v_idx: circuit.one}
                continue
            sem_g = circuit.gates[circuit.gate_var_index[v_idx]][3]
            if sem_g in sem_idem:
                sem_idem[cur] = sem_idem[sem_g]
            else:
                stack.append((cur, True))
                stack.append((sem_g, False))
            continue
        if expanded:
            if kind == "add":
                la, lb = sem_idem[spec[1]], sem_idem[spec[2]]
                res: dict[int, int] = {}
                for k in set(la) | set(lb):
                    val = circuit.add(la.get(k, circuit.zero),
                                      lb.get(k, circuit.zero))
                    if val != circuit.zero:
                        res[k] = val
                sem_idem[cur] = res
            else:
                a, b = spec[1], spec[2]
                la, lb = sem_idem[a], sem_idem[b]
                b_sq = circuit.mul(b, b)
                res = {}
                for k in set(la) | set(lb):
                    t1 = circuit.mul(la.get(k, circuit.zero), b_sq)
                    t2 = circuit.mul(a, lb.get(k, circuit.zero))
                    val = circuit.add(t1, t2)
                    if val != circuit.zero:
                        res[k] = val
                sem_idem[cur] = res
            continue
        stack.append((cur, True))
        if spec[2] not in sem_idem:
            stack.append((spec[2], False))
        if spec[1] not in sem_idem:
            stack.append((spec[1], False))
    return sem_idem[node]


def compile_f2_idempotence(circuit: F2Circuit) -> list[dict[int, int]]:
    """Build U_{g, i}(x) such that t_g(x)^2 + t_g(x) = sum_i U_{g, i}(x_i^2 + x_i)."""
    sem_idem: dict[int, dict[int, int]] = {}
    return [_f2_ensure_idem(circuit, sem, sem_idem) for _, _, _, sem in circuit.gates]


def compile_z_idempotence(circuit: ZCircuit) -> list[dict[int, int]]:
    """Build U_{g, i}(x) over Z such that t_g(x)^2 - t_g(x) = sum_i U_{g, i}(x_i^2 - x_i)."""
    gate_idem: list[dict[int, int]] = []
    node_idem: dict[int, dict[int, int]] = {
        circuit.zero: {},
        circuit.one: {},
    }
    for i, inp in enumerate(circuit.inputs):
        node_idem[inp] = {i: circuit.one}

    two = circuit.const(2)
    for op, wire_parents, _, sem in circuit.gates:
        sem_p = []
        for wp in wire_parents:
            spec = circuit.nodes[wp]
            if spec[0] == "var" and spec[1] >= circuit.num_inputs:
                gid_p = circuit.gate_var_index[spec[1]]
                sem_p.append(circuit.gates[gid_p][3])
            else:
                sem_p.append(wp)
        if op == "not":
            gate_idem.append(dict(node_idem[sem_p[0]]))
        elif op == "and":
            a, b = sem_p
            la, lb = node_idem[a], node_idem[b]
            b_sq = circuit.mul(b, b)
            res = {}
            for k in set(la) | set(lb):
                val = circuit.add(
                    circuit.mul(la.get(k, circuit.zero), b_sq),
                    circuit.mul(a, lb.get(k, circuit.zero)),
                )
                if val != circuit.zero:
                    res[k] = val
            gate_idem.append(res)
        elif op == "or":
            a, b = sem_p
            la, lb = node_idem[a], node_idem[b]
            not_a = circuit.sub(circuit.one, a)
            not_b = circuit.sub(circuit.one, b)
            not_b_sq = circuit.mul(not_b, not_b)
            res = {}
            for k in set(la) | set(lb):
                val = circuit.add(
                    circuit.mul(la.get(k, circuit.zero), not_b_sq),
                    circuit.mul(not_a, lb.get(k, circuit.zero)),
                )
                if val != circuit.zero:
                    res[k] = val
            gate_idem.append(res)
        elif op == "xor":
            a, b = sem_p
            la, lb = node_idem[a], node_idem[b]
            factor = circuit.sub(circuit.one, circuit.mul(two, b))
            factor_sq = circuit.mul(factor, factor)
            res = {}
            for k in set(la) | set(lb):
                val = circuit.add(
                    circuit.mul(la.get(k, circuit.zero), factor_sq),
                    lb.get(k, circuit.zero),
                )
                if val != circuit.zero:
                    res[k] = val
            gate_idem.append(res)
        node_idem[sem] = gate_idem[-1]
    return gate_idem


def project_f2_to_input_multipliers(
    circuit: F2Circuit,
    target_sem: int,
    q_input: dict[int, int],
    r_gate: dict[int, int],
    b_out_mult: int | None = None,
    out_gid: int | None = None,
) -> list[int]:
    """Project an extended-variable F_2 certificate to input-only multipliers."""
    sub_map = {
        circuit.nodes[wire][1]: sem
        for _, _, wire, sem in circuit.gates
    }
    sub_cache: dict[int, int] = {}
    idem_cache: dict[int, dict[int, int]] = {}
    out = [circuit.zero] * circuit.num_inputs

    for i, mult in q_input.items():
        if mult != circuit.zero:
            proj = circuit.substitute(mult, sub_map, cache=sub_cache)
            if b_out_mult is not None:
                proj = circuit.mul(target_sem, proj)
            out[i] = circuit.add(out[i], proj)

    for g, mult in r_gate.items():
        if mult != circuit.zero:
            proj = circuit.substitute(mult, sub_map, cache=sub_cache)
            if b_out_mult is not None:
                proj = circuit.mul(target_sem, proj)
            u_g = _f2_ensure_idem(circuit, circuit.gates[g][3], idem_cache)
            for i, u_gi in u_g.items():
                out[i] = circuit.add(out[i], circuit.mul(proj, u_gi))

    if b_out_mult is not None:
        if out_gid is None:
            raise ValueError("out_gid is required when b_out_mult is provided")
        b_proj = circuit.substitute(b_out_mult, sub_map, cache=sub_cache)
        u_o = _f2_ensure_idem(circuit, circuit.gates[out_gid][3], idem_cache)
        for i, u_oi in u_o.items():
            out[i] = circuit.add(out[i], circuit.mul(b_proj, u_oi))

    return out


# ---------------------------------------------------------------------------
# Cone-Gated Symbolic Division over F_2
# ---------------------------------------------------------------------------

def cone_gated_eliminate_one(
    circuit: F2Circuit,
    root: int,
    var_idx: int,
) -> tuple[int, int]:
    """Divide `root` by (x_var^2 + x_var) over F_2 using cone & multilinearity bypass."""
    if var_idx not in circuit.cone(root) or circuit.is_multilinear(root):
        return circuit.zero, root

    x = circuit.inputs[var_idx]
    g_poly = circuit.bool_gen_node(var_idx)
    state: dict[int, tuple[int, int, int]] = {}
    for nid in circuit.reachable([root]):
        if var_idx not in circuit.cone(nid):
            state[nid] = (circuit.zero, nid, nid)
            continue
        spec = circuit.nodes[nid]
        kind = spec[0]
        if kind == "const":
            state[nid] = (circuit.zero, nid, nid)
        elif kind == "var":
            if spec[1] == var_idx:
                state[nid] = (circuit.zero, circuit.zero, circuit.one)
            else:
                state[nid] = (circuit.zero, nid, nid)
        elif kind == "add":
            ql, l0, l1 = state[spec[1]]
            qr, r0, r1 = state[spec[2]]
            state[nid] = (
                circuit.add(ql, qr),
                circuit.add(l0, r0),
                circuit.add(l1, r1),
            )
        else:
            a, b = spec[1], spec[2]
            ql, l0, l1 = state[a]
            qr, r0, r1 = state[b]
            if var_idx not in circuit.cone(a):
                state[nid] = (
                    circuit.mul(a, qr),
                    circuit.mul(a, r0),
                    circuit.mul(a, r1),
                )
                continue
            if var_idx not in circuit.cone(b):
                state[nid] = (
                    circuit.mul(ql, b),
                    circuit.mul(l0, b),
                    circuit.mul(l1, b),
                )
                continue
            dl = circuit.add(l0, l1)
            dr = circuit.add(r0, r1)
            rl = circuit.add(l0, circuit.mul(dl, x))
            rr = circuit.add(r0, circuit.mul(dr, x))
            q = circuit.add_many((
                circuit.mul(circuit.mul(ql, qr), g_poly),
                circuit.mul(ql, rr),
                circuit.mul(qr, rl),
                circuit.mul(dl, dr),
            ))
            state[nid] = (q, circuit.mul(l0, r0), circuit.mul(l1, r1))

    q, r0, r1 = state[root]
    rem = r0 if r0 == r1 else circuit.add(r0, circuit.mul(circuit.add(r0, r1), x))
    return q, rem


def cone_gated_eliminate_all(
    circuit: F2Circuit,
    root: int,
    var_order: list[int] | None = None,
) -> tuple[dict[int, int], int]:
    """Iteratively eliminate variables in `var_order` modulo (x_i^2 + x_i)."""
    if var_order is None:
        var_order = sorted(circuit.cone(root))
    cur = root
    quots: dict[int, int] = {}
    for v in var_order:
        if circuit.is_multilinear(cur):
            break
        if v not in circuit.cone(cur):
            continue
        q, cur = cone_gated_eliminate_one(circuit, cur, v)
        if q != circuit.zero:
            quots[v] = circuit.add(quots.get(v, circuit.zero), q)
    return quots, cur


# ---------------------------------------------------------------------------
# Deterministic Local-Trace Ideal Proof System over F_2 (zero PIT)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LocalLemmaSpec:
    """A constant-arity polynomial identity verified once in F_2[W_0..W_{k-1}]."""
    name: str
    num_wires: int
    target_poly: tuple[tuple[int, ...], ...]
    premises: tuple[tuple[tuple[int, ...], ...], ...]
    premise_mults: tuple[tuple[tuple[int, ...], ...], ...]
    bool_mults: tuple[tuple[tuple[int, ...], ...], ...]


def _sparse_to_f2_node(
    circuit: F2Circuit,
    vars_order: list[int],
    exps: tuple[tuple[int, ...], ...] | list[tuple[int, ...]] | dict[tuple[int, ...], int],
) -> int:
    """Build canonical F2Circuit node for a sparse polynomial sum of monomials."""
    parity: dict[int, int] = {}
    exp_iter = exps.keys() if isinstance(exps, dict) else exps
    for exp in exp_iter:
        if isinstance(exps, dict) and (exps[exp] & 1) == 0:
            continue
        factors: list[int] = []
        skip = False
        for w, p in zip(vars_order, exp):
            if p == 0:
                continue
            if w == circuit.zero:
                skip = True
                break
            if w == circuit.one:
                continue
            for _ in range(p):
                factors.append(w)
        if skip:
            continue
        factors.sort()
        term = circuit.one
        for fw in factors:
            term = circuit.mul(term, fw)
        if term != circuit.zero:
            parity[term] = parity.get(term, 0) ^ 1
            if parity[term] == 0:
                del parity[term]
    acc = circuit.zero
    for term in sorted(parity.keys(), reverse=True):
        acc = circuit.add(term, acc)
    return acc


def _eval_template_poly(
    circuit: F2Circuit,
    poly: tuple[tuple[int, ...], ...],
    wires: tuple[int, ...],
) -> int:
    return _sparse_to_f2_node(circuit, list(wires), poly)


def _packed_sparse_to_f2_node(
    circuit: F2Circuit,
    leaves: list[int],
    poly_set: set[int],
) -> int:
    """Build canonical F2Circuit node from 16-bit-packed monomial integer set."""
    parity: dict[int, int] = {}
    nvars = len(leaves)
    for code in poly_set:
        factors: list[int] = []
        tmp = code
        j = 0
        while tmp and j < nvars:
            p = tmp & 0xFFFF
            if p:
                w = leaves[j]
                if p == 1:
                    factors.append(w)
                else:
                    factors.extend((w,) * p)
            tmp >>= 16
            j += 1
        factors.sort()
        term = circuit.one
        for fw in factors:
            term = circuit.mul(term, fw)
        if term != circuit.zero:
            parity[term] = parity.get(term, 0) ^ 1
            if parity[term] == 0:
                del parity[term]
    acc = circuit.zero
    for term in sorted(parity.keys(), reverse=True):
        acc = circuit.add(term, acc)
    return acc


def _extract_local_ring_poly(
    circuit: F2Circuit,
    roots: tuple[int, ...],
    opaque_atoms: tuple[int, ...] = (),
    max_vars: int = 16,
    max_nodes: int = 512,
    max_terms: int = 1024,
) -> tuple[list[int], dict[int, set[int]]] | None:
    """Expand shallow DAG over variables + opaque atoms using 16-bit-packed monomials."""
    atom_set = set(opaque_atoms) - {circuit.zero, circuit.one}
    seen: set[int] = set()
    postorder: list[int] = []
    leaf_set: set[int] = set()

    for r in roots:
        stack: list[tuple[int, bool]] = [(r, False)]
        while stack:
            cur, expanded = stack.pop()
            if cur in seen:
                continue
            if expanded:
                seen.add(cur)
                postorder.append(cur)
                if len(seen) > max_nodes:
                    return None
                continue
            spec = circuit.nodes[cur]
            if cur in atom_set or spec[0] == "var":
                seen.add(cur)
                postorder.append(cur)
                leaf_set.add(cur)
                if len(seen) > max_nodes or len(leaf_set) > max_vars:
                    return None
                continue
            if spec[0] == "const":
                seen.add(cur)
                postorder.append(cur)
                continue
            stack.append((cur, True))
            if spec[2] not in seen:
                stack.append((spec[2], False))
            if spec[1] not in seen:
                stack.append((spec[1], False))

    leaves = sorted(leaf_set)
    leaf_idx = {nid: j for j, nid in enumerate(leaves)}
    poly_map: dict[int, set[int]] = {}
    deg_bound: dict[int, int] = {}

    for nid in postorder:
        idx = leaf_idx.get(nid)
        if idx is not None:
            poly_map[nid] = {1 << (16 * idx)}
            deg_bound[nid] = 1
            continue
        spec = circuit.nodes[nid]
        kind = spec[0]
        if kind == "const":
            poly_map[nid] = set() if spec[1] == 0 else {0}
            deg_bound[nid] = 0
        elif kind == "add":
            a, b = spec[1], spec[2]
            p = poly_map[a] ^ poly_map[b]
            if len(p) > max_terms:
                return None
            poly_map[nid] = p
            da, db = deg_bound[a], deg_bound[b]
            deg_bound[nid] = da if da >= db else db
        else:
            a, b = spec[1], spec[2]
            d = deg_bound[a] + deg_bound[b]
            if d > 65535:
                return None
            pa, pb = poly_map[a], poly_map[b]
            if len(pa) * len(pb) == 0:
                poly_map[nid] = set()
                deg_bound[nid] = 0
                continue
            if len(pa) > len(pb):
                pa, pb = pb, pa
            out: set[int] = set()
            for ea in pa:
                for eb in pb:
                    e = ea + eb
                    if e in out:
                        out.remove(e)
                    else:
                        out.add(e)
                if len(out) > max_terms:
                    return None
            poly_map[nid] = out
            deg_bound[nid] = d
    return leaves, poly_map


def verify_local_lemma_spec(spec: LocalLemmaSpec) -> bool:
    """Verify in O(1) that target = sum M_a P_a + sum B_j (W_j^2 + W_j) in F_2[W]."""
    k = spec.num_wires

    def to_dict(exps):
        d: dict[tuple[int, ...], int] = {}
        for e in exps:
            if len(e) != k:
                raise ValueError(f"exponent length {len(e)} != {k}")
            d[e] = d.get(e, 0) ^ 1
            if d[e] == 0:
                del d[e]
        return d

    lhs = to_dict(spec.target_poly)
    rhs: dict[tuple[int, ...], int] = {}

    for p_exps, m_exps in zip(spec.premises, spec.premise_mults):
        rhs = _f2_poly_add(rhs, _f2_poly_mul(to_dict(m_exps), to_dict(p_exps)))

    for j, b_exps in enumerate(spec.bool_mults):
        e2 = [0] * k
        e2[j] = 2
        e1 = [0] * k
        e1[j] = 1
        gen = {tuple(e2): 1, tuple(e1): 1}
        rhs = _f2_poly_add(rhs, _f2_poly_mul(to_dict(b_exps), gen))

    return lhs == rhs


def _solve_local_lemma_multipliers(
    num_wires: int,
    target_exps: tuple[tuple[int, ...], ...],
    premise_exps_list: tuple[tuple[tuple[int, ...], ...], ...],
) -> tuple[tuple[tuple[tuple[int, ...], ...], ...],
           tuple[tuple[tuple[int, ...], ...], ...]]:
    """Derive exact sparse multipliers for a constant-size local lemma in F_2[W]."""
    k = num_wires
    if k > 7:
        raise ValueError("local lemmas must have at most 7 wires")

    def to_dict(exps):
        d: dict[tuple[int, ...], int] = {}
        for e in exps:
            d[e] = d.get(e, 0) ^ 1
            if d[e] == 0:
                del d[e]
        return d

    def eval_dict(d, mask: int) -> int:
        val = 0
        for exp, c in d.items():
            if not c:
                continue
            term = 1
            for j, p in enumerate(exp):
                if p and not ((mask >> j) & 1):
                    term = 0
                    break
            val ^= term
        return val

    t_dict = to_dict(target_exps)
    p_dicts = [to_dict(p) for p in premise_exps_list]

    cand_exps = [
        tuple((mask >> j) & 1 for j in range(k))
        for mask in range(1 << k)
        if mask.bit_count() <= 4
    ]

    cols: list[tuple[int, tuple[int, ...], int]] = []
    for a_idx, pd in enumerate(p_dicts):
        p_vals = [eval_dict(pd, m) for m in range(1 << k)]
        for ce in cand_exps:
            col_mask = 0
            for m in range(1 << k):
                if p_vals[m] and all(
                    (not p) or ((m >> j) & 1) for j, p in enumerate(ce)
                ):
                    col_mask |= 1 << m
            if col_mask:
                cols.append((a_idx, ce, col_mask))

    rhs_mask = 0
    for m in range(1 << k):
        if eval_dict(t_dict, m):
            rhs_mask |= 1 << m

    pivots: dict[int, tuple[int, int]] = {}
    for idx, (_, _, col_mask) in enumerate(cols):
        vec = col_mask
        combo = 1 << idx
        while vec:
            lsb = (vec & -vec).bit_length() - 1
            if lsb in pivots:
                p_vec, p_combo = pivots[lsb]
                vec ^= p_vec
                combo ^= p_combo
            else:
                pivots[lsb] = (vec, combo)
                break

    sol_combo = 0
    rem = rhs_mask
    while rem:
        lsb = (rem & -rem).bit_length() - 1
        if lsb not in pivots:
            raise ValueError("local lemma identity does not hold on {0,1}^k")
        p_vec, p_combo = pivots[lsb]
        rem ^= p_vec
        sol_combo ^= p_combo

    prem_mults: list[dict[tuple[int, ...], int]] = [{} for _ in p_dicts]
    for idx, (a_idx, ce, _) in enumerate(cols):
        if (sol_combo >> idx) & 1:
            prem_mults[a_idx] = _f2_poly_add(prem_mults[a_idx], {ce: 1})

    diff = dict(t_dict)
    for m_dict, p_dict in zip(prem_mults, p_dicts):
        diff = _f2_poly_add(diff, _f2_poly_mul(m_dict, p_dict))

    bool_mults: list[dict[tuple[int, ...], int]] = [{} for _ in range(k)]
    cur = diff
    for j in range(k):
        nxt: dict[tuple[int, ...], int] = {}
        q_j: dict[tuple[int, ...], int] = {}
        for exp, coeff in cur.items():
            if not coeff:
                continue
            deg = exp[j]
            if deg <= 1:
                nxt[exp] = nxt.get(exp, 0) ^ 1
                if nxt[exp] == 0:
                    del nxt[exp]
            else:
                base = list(exp)
                for r in range(deg - 1):
                    base[j] = r
                    bexp = tuple(base)
                    q_j[bexp] = q_j.get(bexp, 0) ^ 1
                    if q_j[bexp] == 0:
                        del q_j[bexp]
                base[j] = 1
                bexp = tuple(base)
                nxt[bexp] = nxt.get(bexp, 0) ^ 1
                if nxt[bexp] == 0:
                    del nxt[bexp]
        bool_mults[j] = q_j
        cur = nxt

    if cur:
        raise ValueError(f"residual not zero after Boolean division: {cur}")

    return (
        tuple(tuple(sorted(d.keys())) for d in prem_mults),
        tuple(tuple(sorted(d.keys())) for d in bool_mults),
    )


@dataclass(frozen=True)
class ProofLine:
    node: int
    rule: str
    args: tuple


class IdealProofTrace:
    """Deterministic local-trace derivation system for I_ext over F_2."""

    def __init__(self, circuit: F2Circuit) -> None:
        self.circuit = circuit
        self.lines: list[ProofLine] = []
        self.lemmas: dict[str, LocalLemmaSpec] = {}
        self._bool_cache: dict[int, int] = {}
        self._gate_cache: dict[int, int] = {}

    def register_lemma(self, spec: LocalLemmaSpec) -> None:
        if spec.name in self.lemmas:
            return
        if not verify_local_lemma_spec(spec):
            raise ValueError(f"invalid local lemma {spec.name!r}")
        self.lemmas[spec.name] = spec

    def axiom_bool(self, var_idx: int) -> int:
        if var_idx in self._bool_cache:
            return self._bool_cache[var_idx]
        node = self.circuit.bool_gen_node(var_idx)
        lid = len(self.lines)
        self.lines.append(ProofLine(node=node, rule="AXIOM_BOOL", args=(var_idx,)))
        self._bool_cache[var_idx] = lid
        return lid

    def axiom_gate(self, gid: int) -> int:
        if gid in self._gate_cache:
            return self._gate_cache[gid]
        node = self.circuit.gate_equation_node(gid)
        lid = len(self.lines)
        self.lines.append(ProofLine(node=node, rule="AXIOM_GATE", args=(gid,)))
        self._gate_cache[gid] = lid
        return lid

    def combine(self, alpha: int, line_a: int, beta: int, line_b: int) -> int:
        c = self.circuit
        node = c.add(
            c.mul(alpha, self.lines[line_a].node),
            c.mul(beta, self.lines[line_b].node),
        )
        lid = len(self.lines)
        self.lines.append(ProofLine(
            node=node, rule="COMBINE", args=(alpha, line_a, beta, line_b),
        ))
        return lid

    def scale(self, alpha: int, line_a: int) -> int:
        c = self.circuit
        node = c.mul(alpha, self.lines[line_a].node)
        lid = len(self.lines)
        self.lines.append(ProofLine(
            node=node, rule="COMBINE", args=(alpha, line_a, c.zero, line_a),
        ))
        return lid

    def add_lines(self, line_a: int, line_b: int) -> int:
        return self.combine(self.circuit.one, line_a, self.circuit.one, line_b)

    def zero_line(self) -> int:
        """Return a ProofLine whose node is syntactically circuit.zero."""
        if self.circuit.num_inputs > 0:
            seed = self.axiom_bool(0)
        elif self.circuit.gates:
            seed = self.axiom_gate(0)
        else:
            raise ValueError("cannot construct zero line on empty 0-variable circuit")
        return self.scale(self.circuit.zero, seed)

    def local_lemma(
        self,
        lemma_name: str,
        wires: tuple[int, ...],
        premise_lines: tuple[int, ...],
    ) -> int:
        spec = self.lemmas[lemma_name]
        if len(wires) != spec.num_wires:
            raise ValueError("wire count mismatch")
        if len(premise_lines) != len(spec.premises):
            raise ValueError("premise count mismatch")
        node = _eval_template_poly(self.circuit, spec.target_poly, wires)
        lid = len(self.lines)
        self.lines.append(ProofLine(
            node=node,
            rule="LOCAL_LEMMA",
            args=(lemma_name, wires, premise_lines),
        ))
        return lid

    def rewrite(
        self,
        src_line: int,
        dst_node: int,
        opaque_atoms: tuple[int, ...] = (),
    ) -> int:
        c = self.circuit
        src_node = self.lines[src_line].node
        if dst_node == src_node:
            return src_line
        atoms = tuple(dict.fromkeys(
            a for a in opaque_atoms if a not in (c.zero, c.one)
        ))
        lid = len(self.lines)
        self.lines.append(ProofLine(
            node=dst_node,
            rule="RING_REWRITE",
            args=(src_line, atoms),
        ))
        return lid

    def canonical_rewrite(
        self,
        src_line: int,
        opaque_atoms: tuple[int, ...] = (),
    ) -> int:
        c = self.circuit
        src_node = self.lines[src_line].node
        atoms = tuple(dict.fromkeys(
            a for a in opaque_atoms if a not in (c.zero, c.one)
        ))
        cache = getattr(self, "_canonical_node_cache", None)
        if cache is None:
            cache = {}
            self._canonical_node_cache = cache
        key = (src_node, atoms)
        dst_node = cache.get(key)
        if dst_node is None:
            extracted = _extract_local_ring_poly(c, (src_node,), atoms)
            if extracted is None:
                raise ValueError("local polynomial rewrite exceeded bounded expansion limits")
            leaves, poly_map = extracted
            dst_node = _packed_sparse_to_f2_node(c, leaves, poly_map[src_node])
            cache[key] = dst_node
        return self.rewrite(src_line, dst_node, atoms)

    def verify(self) -> bool:
        """Deterministically verify every step of the trace in polynomial time."""
        c = self.circuit
        for spec in self.lemmas.values():
            if (len(spec.premises) != len(spec.premise_mults)
                    or len(spec.bool_mults) != spec.num_wires
                    or not verify_local_lemma_spec(spec)):
                return False
        for idx, line in enumerate(self.lines):
            if line.rule == "AXIOM_BOOL":
                (var_idx,) = line.args
                if line.node != c.bool_gen_node(var_idx):
                    return False
            elif line.rule == "AXIOM_GATE":
                (gid,) = line.args
                if line.node != c.gate_equation_node(gid):
                    return False
            elif line.rule == "COMBINE":
                alpha, la, beta, lb = line.args
                if not (0 <= la < idx and 0 <= lb < idx):
                    return False
                expected = c.add(
                    c.mul(alpha, self.lines[la].node),
                    c.mul(beta, self.lines[lb].node),
                )
                if line.node != expected:
                    return False
            elif line.rule == "RING_REWRITE":
                src_line, atoms = line.args
                if not (0 <= src_line < idx) or len(atoms) > 12:
                    return False
                src_node = self.lines[src_line].node
                extracted = _extract_local_ring_poly(c, (src_node, line.node), atoms)
                if extracted is None:
                    return False
                _, poly_map = extracted
                if poly_map[src_node] != poly_map[line.node]:
                    return False
            elif line.rule == "LOCAL_LEMMA":
                lemma_name, wires, premise_lines = line.args
                if lemma_name not in self.lemmas:
                    return False
                spec = self.lemmas[lemma_name]
                if (len(wires) != spec.num_wires
                        or len(premise_lines) != len(spec.premises)):
                    return False
                for j, b_mult in enumerate(spec.bool_mults):
                    if not b_mult:
                        continue
                    wspec = c.nodes[wires[j]]
                    if wspec[0] not in ("var", "const"):
                        return False
                for p_exps, plid in zip(spec.premises, premise_lines):
                    if not (0 <= plid < idx):
                        return False
                    pnode = _eval_template_poly(c, p_exps, wires)
                    if pnode != self.lines[plid].node:
                        return False
                expected = _eval_template_poly(c, spec.target_poly, wires)
                if line.node != expected:
                    return False
            else:
                return False
        return True

    def extract_multipliers(
        self, target_line: int,
    ) -> tuple[dict[int, int], dict[int, int], dict[int, int]]:
        """Compile verified trace multipliers up to `target_line`."""
        c = self.circuit
        demand: dict[int, int] = {target_line: c.one}
        a_gates: dict[int, int] = {}
        q_inputs: dict[int, int] = {}
        r_gates: dict[int, int] = {}

        for lid in range(target_line, -1, -1):
            mult = demand.get(lid, c.zero)
            if mult == c.zero:
                continue
            line = self.lines[lid]
            if line.rule == "AXIOM_BOOL":
                (var_idx,) = line.args
                if var_idx < c.num_inputs:
                    q_inputs[var_idx] = c.add(q_inputs.get(var_idx, c.zero), mult)
                else:
                    gid = c.gate_var_index[var_idx]
                    r_gates[gid] = c.add(r_gates.get(gid, c.zero), mult)
            elif line.rule == "AXIOM_GATE":
                (gid,) = line.args
                a_gates[gid] = c.add(a_gates.get(gid, c.zero), mult)
            elif line.rule == "COMBINE":
                alpha, la, beta, lb = line.args
                if alpha != c.zero:
                    demand[la] = c.add(demand.get(la, c.zero), c.mul(mult, alpha))
                if beta != c.zero:
                    demand[lb] = c.add(demand.get(lb, c.zero), c.mul(mult, beta))
            elif line.rule == "RING_REWRITE":
                src_line, _ = line.args
                demand[src_line] = c.add(demand.get(src_line, c.zero), mult)
            elif line.rule == "LOCAL_LEMMA":
                lemma_name, wires, premise_lines = line.args
                spec = self.lemmas[lemma_name]
                for plid, m_exps in zip(premise_lines, spec.premise_mults):
                    if not m_exps:
                        continue
                    m_node = _eval_template_poly(c, m_exps, wires)
                    demand[plid] = c.add(demand.get(plid, c.zero), c.mul(mult, m_node))
                for j, b_exps in enumerate(spec.bool_mults):
                    if not b_exps:
                        continue
                    wspec = c.nodes[wires[j]]
                    if wspec[0] == "const":
                        continue
                    var_idx = wspec[1]
                    b_node = _eval_template_poly(c, b_exps, wires)
                    term = c.mul(mult, b_node)
                    if var_idx < c.num_inputs:
                        q_inputs[var_idx] = c.add(q_inputs.get(var_idx, c.zero), term)
                    else:
                        gid = c.gate_var_index[var_idx]
                        r_gates[gid] = c.add(r_gates.get(gid, c.zero), term)

        return a_gates, q_inputs, r_gates


# ---------------------------------------------------------------------------
# Precomputed Constant-Arity Bit-Slice Local Lemmas
# ---------------------------------------------------------------------------

def _build_full_adder_lemmas() -> dict[str, LocalLemmaSpec]:
    """Construct and verify the O(1)-size bit-slice lemmas once."""
    lemmas: dict[str, LocalLemmaSpec] = {}

    # Lemma 1: IsZero bit-slice invariant for C = A + B
    prem_sum = ((0, 0, 0, 1, 0), (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0))
    prem_carry = ((0, 0, 0, 0, 1), (1, 1, 0, 0, 0), (1, 0, 1, 0, 0), (0, 1, 1, 0, 0))
    target_iz = (
        (0, 0, 0, 1, 0), (0, 0, 0, 0, 1), (0, 0, 0, 1, 1),
        (1, 0, 0, 0, 0), (0, 1, 0, 0, 0), (0, 0, 1, 0, 0),
        (1, 1, 0, 0, 0), (1, 0, 1, 0, 0), (0, 1, 1, 0, 0), (1, 1, 1, 0, 0),
    )
    pm, bm = _solve_local_lemma_multipliers(5, target_iz, (prem_sum, prem_carry))
    lemmas["iszero_step"] = LocalLemmaSpec(
        name="iszero_step", num_wires=5, target_poly=target_iz,
        premises=(prem_sum, prem_carry), premise_mults=pm, bool_mults=bm,
    )

    # Lemma 2: Slack-complement bit verification for A + Bbar = (1,...,1), c_in = 0
    p6_sum = ((0, 0, 0, 1, 0, 0), (1, 0, 0, 0, 0, 0), (0, 1, 0, 0, 0, 0), (0, 0, 1, 0, 0, 0))
    p6_carry = ((0, 0, 0, 0, 1, 0), (1, 1, 0, 0, 0, 0), (1, 0, 1, 0, 0, 0), (0, 1, 1, 0, 0, 0))
    p6_gs1 = ((0, 0, 0, 1, 0, 1), (0, 0, 0, 0, 0, 1))
    p6_gc = ((0, 0, 1, 0, 0, 1),)
    t6_eq = ((1, 0, 0, 0, 0, 1), (0, 1, 0, 0, 0, 1), (0, 0, 0, 0, 0, 1))
    pm, bm = _solve_local_lemma_multipliers(6, t6_eq, (p6_sum, p6_carry, p6_gs1, p6_gc))
    lemmas["comp_eq_bit"] = LocalLemmaSpec(
        name="comp_eq_bit", num_wires=6, target_poly=t6_eq,
        premises=(p6_sum, p6_carry, p6_gs1, p6_gc),
        premise_mults=pm, bool_mults=bm,
    )
    t6_carry = ((0, 0, 0, 0, 1, 1),)
    pm, bm = _solve_local_lemma_multipliers(6, t6_carry, (p6_sum, p6_carry, p6_gs1, p6_gc))
    lemmas["comp_eq_carry"] = LocalLemmaSpec(
        name="comp_eq_carry", num_wires=6, target_poly=t6_carry,
        premises=(p6_sum, p6_carry, p6_gs1, p6_gc),
        premise_mults=pm, bool_mults=bm,
    )

    # Lemma 3: Associativity of addition (A+B)+C vs A+(B+C)
    def w7(idx):
        e = [0] * 7
        e[idx] = 1
        return {tuple(e): 1}

    A, B, C, c1, c2, d1, d2 = (w7(i) for i in range(7))

    def maj7(u, v, w):
        return _f2_poly_add(_f2_poly_mul(u, v),
                            _f2_poly_mul(w, _f2_poly_add(u, v)))

    X = _f2_poly_add(_f2_poly_add(A, B), c1)
    Y = _f2_poly_add(_f2_poly_add(B, C), d1)
    c1n = maj7(A, B, c1)
    c2n = maj7(X, C, c2)
    d1n = maj7(B, C, d1)
    d2n = maj7(A, Y, d2)

    p_ds = tuple(sorted(_f2_poly_add(_f2_poly_add(c1, c2), _f2_poly_add(d1, d2)).keys()))
    p_dt = tuple(sorted(_f2_poly_add(_f2_poly_mul(c1, c2), _f2_poly_mul(d1, d2)).keys()))
    t_dsn = tuple(sorted(_f2_poly_add(_f2_poly_add(c1n, c2n), _f2_poly_add(d1n, d2n)).keys()))
    t_dtn = tuple(sorted(_f2_poly_add(_f2_poly_mul(c1n, c2n), _f2_poly_mul(d1n, d2n)).keys()))

    pm, bm = _solve_local_lemma_multipliers(7, t_dsn, (p_ds, p_dt))
    lemmas["assoc_ds"] = LocalLemmaSpec(
        name="assoc_ds", num_wires=7, target_poly=t_dsn,
        premises=(p_ds, p_dt), premise_mults=pm, bool_mults=bm,
    )
    pm, bm = _solve_local_lemma_multipliers(7, t_dtn, (p_ds, p_dt))
    lemmas["assoc_dt"] = LocalLemmaSpec(
        name="assoc_dt", num_wires=7, target_poly=t_dtn,
        premises=(p_ds, p_dt), premise_mults=pm, bool_mults=bm,
    )

    return lemmas


LOCAL_ADDER_LEMMAS = _build_full_adder_lemmas()


# ---------------------------------------------------------------------------
# Bit-Vector Binary Arithmetic Builder & Certified Bit-Algebra Engine
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BitAddRecord:
    """Record of one M-bit ripple-carry addition S = A + B."""
    a: tuple[int, ...]
    b: tuple[int, ...]
    sum_bits: tuple[int, ...]
    carries: tuple[int, ...]
    sum_gids: tuple[int, ...]
    carry_gids: tuple[int, ...]


class BitSliceBuilder:
    """Build F_2 binary-adder circuits and certified compositional ideal proofs."""

    def __init__(self, circuit: F2Circuit, trace: IdealProofTrace, width: int) -> None:
        self.circuit = circuit
        self.trace = trace
        self.width = width
        for spec in LOCAL_ADDER_LEMMAS.values():
            self.trace.register_lemma(spec)
        self.add_records: dict[tuple[tuple[int, ...], tuple[int, ...]], BitAddRecord] = {}
        self._lit_neg_cache: dict[int, int] = {}
        self._assoc_cache: dict[tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]], tuple[list[int], int]] = {}

    def const_vec(self, value: int) -> tuple[int, ...]:
        c = self.circuit
        return tuple(c.const((value >> k) & 1) for k in range(self.width))

    def literal_bit(self, var_idx: int, negated: bool) -> int:
        c = self.circuit
        v = c.var(var_idx)
        if not negated:
            return v
        if var_idx not in self._lit_neg_cache:
            wire, _ = self._gate("not", v)
            self._lit_neg_cache[var_idx] = wire
        return self._lit_neg_cache[var_idx]

    def weighted_lit_vec(self, weight: int, bit_wire: int) -> tuple[int, ...]:
        c = self.circuit
        return tuple(
            bit_wire if ((weight >> k) & 1) else c.zero
            for k in range(self.width)
        )

    def shift_left(self, vec: tuple[int, ...], shift: int) -> tuple[int, ...]:
        c = self.circuit
        if shift == 0:
            return vec
        if shift >= self.width:
            return (c.zero,) * self.width
        return (c.zero,) * shift + vec[:self.width - shift]

    def _gate(self, op: str, *parents: int) -> tuple[int, int]:
        c = self.circuit
        sem_p = tuple(c.semantic_of(p) for p in parents)
        wire, _ = c.new_gate_var(op, tuple(parents), sem_p)
        gid = c.gate_var_index[c.nodes[wire][1]]
        return wire, gid

    def add_vecs(self, a: tuple[int, ...], b: tuple[int, ...]) -> BitAddRecord:
        """Build ripple-carry adder for S = A + B over width bits."""
        key = (a, b) if a <= b else (b, a)
        if key in self.add_records:
            return self.add_records[key]
        a, b = key
        c = self.circuit
        carries = [c.zero]
        sum_bits = []
        sum_gids = []
        carry_gids = []

        for k in range(self.width):
            ak, bk, ck = a[k], b[k], carries[-1]
            ab_xor, ab_gid = self._gate("xor", ak, bk)
            sk, s_gid = self._gate("xor", ab_xor, ck)
            ab_and, aand_gid = self._gate("and", ak, bk)
            cab_and, cand_gid = self._gate("and", ck, ab_xor)
            cnxt, c_gid = self._gate("or", ab_and, cab_and)

            e_ab_xor = self.trace.axiom_gate(ab_gid)
            e_s = self.trace.axiom_gate(s_gid)
            sum_eq_line = self.trace.add_lines(e_s, e_ab_xor)

            e_ab_and = self.trace.axiom_gate(aand_gid)
            e_cab = self.trace.axiom_gate(cand_gid)
            e_c = self.trace.axiom_gate(c_gid)
            l1 = self.trace.combine(c.one, e_c, c.add(c.one, cab_and), e_ab_and)
            l2 = self.trace.combine(c.one, l1, c.add(c.one, c.mul(ak, bk)), e_cab)
            l3 = self.trace.combine(
                c.one, l2, c.mul(ck, c.add(c.one, c.mul(ak, bk))), e_ab_xor,
            )
            extra = l3
            if c.nodes[ak][0] == "var":
                extra = self.trace.combine(
                    c.one, extra, c.mul(ck, bk), self.trace.axiom_bool(c.nodes[ak][1]),
                )
            if c.nodes[bk][0] == "var":
                extra = self.trace.combine(
                    c.one, extra, c.mul(ck, ak), self.trace.axiom_bool(c.nodes[bk][1]),
                )

            sum_bits.append(sk)
            carries.append(cnxt)
            sum_gids.append(self.trace.canonical_rewrite(sum_eq_line))
            carry_gids.append(self.trace.canonical_rewrite(extra))

        rec = BitAddRecord(
            a=a, b=b,
            sum_bits=tuple(sum_bits),
            carries=tuple(carries),
            sum_gids=tuple(sum_gids),
            carry_gids=tuple(carry_gids),
        )
        self.add_records[key] = rec
        return rec

    def build_chain(self, vecs: list[tuple[int, ...]]) -> tuple[int, ...]:
        if not vecs:
            return (self.circuit.zero,) * self.width
        acc = vecs[0]
        for v in vecs[1:]:
            acc = self.add_vecs(acc, v).sum_bits
        return acc

    def is_zero_poly(self, vec: tuple[int, ...]) -> int:
        """Return polynomial node representing prod_k (1 + vec[k]) over F_2."""
        c = self.circuit
        acc = c.one
        for bk in vec:
            acc = c.mul(acc, c.add(c.one, bk))
        return acc

    def prove_iszero_product(self, rec: BitAddRecord) -> int:
        """Return ProofLine for IsZero(A+B)*(1+carry_out) + IsZero(A)*IsZero(B) in I_ext."""
        c = self.circuit
        p_cur = c.one
        qa_cur = c.one
        qb_cur = c.one
        e_line = None
        for k in range(self.width):
            ak, bk, ck = rec.a[k], rec.b[k], rec.carries[k]
            sk, cnxt = rec.sum_bits[k], rec.carries[k + 1]
            lam_line = self.trace.local_lemma(
                "iszero_step",
                (ak, bk, ck, sk, cnxt),
                (rec.sum_gids[k], rec.carry_gids[k]),
            )
            factor_ab = c.mul(c.add(c.one, ak), c.add(c.one, bk))
            p_nxt = c.mul(p_cur, c.add(c.one, sk))
            qa_nxt = c.mul(qa_cur, c.add(c.one, ak))
            qb_nxt = c.mul(qb_cur, c.add(c.one, bk))
            target = c.add(
                c.mul(p_nxt, c.add(c.one, cnxt)),
                c.mul(qa_nxt, qb_nxt),
            )
            if e_line is None:
                e_line = self.trace.rewrite(lam_line, target)
            else:
                raw = self.trace.combine(p_cur, lam_line, factor_ab, e_line)
                e_line = self.trace.rewrite(raw, target, opaque_atoms=(p_cur, qa_cur, qb_cur))
            p_cur, qa_cur, qb_cur = p_nxt, qa_nxt, qb_nxt
        assert e_line is not None
        return e_line

    def prove_bitvec_eq_trans(self, eq_ab: list[int], eq_bc: list[int]) -> list[int]:
        return [
            self.trace.canonical_rewrite(self.trace.add_lines(la, lb))
            for la, lb in zip(eq_ab, eq_bc)
        ]

    def prove_add_congruence_shared(
        self,
        guard: int,
        a_vec: tuple[int, ...],
        b_vec: tuple[int, ...],
        common_vec: tuple[int, ...],
        eq_ab: list[int],
    ) -> tuple[list[int], int]:
        """Given guard*(A_k + B_k) in I_ext, prove A+C == B+C and carry_out eq."""
        c = self.circuit
        rec_ac = self.add_vecs(a_vec, common_vec)
        rec_bc = self.add_vecs(b_vec, common_vec)
        eq_sum: list[int] = []
        c_eq_line: int | None = None
        for k in range(self.width):
            ak, bk, zk = a_vec[k], b_vec[k], common_vec[k]
            c1k = rec_ac.carries[k]
            e_sums = self.trace.add_lines(rec_ac.sum_gids[k], rec_bc.sum_gids[k])
            if c_eq_line is None:
                s_eq = self.trace.combine(c.one, eq_ab[k], guard, e_sums)
            else:
                s_eq = self.trace.combine(
                    c.one, self.trace.add_lines(eq_ab[k], c_eq_line), guard, e_sums,
                )
            eq_sum.append(self.trace.canonical_rewrite(s_eq, opaque_atoms=(guard,)))

            e_carries = self.trace.add_lines(rec_ac.carry_gids[k], rec_bc.carry_gids[k])
            term_ab = self.trace.combine(guard, e_carries, c.add(zk, c1k), eq_ab[k])
            if c_eq_line is not None:
                c_eq_line = self.trace.combine(c.one, term_ab, c.add(bk, zk), c_eq_line)
            else:
                c_eq_line = term_ab
            c_eq_line = self.trace.canonical_rewrite(c_eq_line, opaque_atoms=(guard,))
        assert c_eq_line is not None
        return eq_sum, c_eq_line

    def prove_associativity(
        self,
        a: tuple[int, ...],
        b: tuple[int, ...],
        d: tuple[int, ...],
    ) -> tuple[list[int], int]:
        """Prove (A + B) + D == A + (B + D) bit-by-bit in I_ext."""
        key = (a, b, d)
        if key in self._assoc_cache:
            eq_cached, ds_cached = self._assoc_cache[key]
            return list(eq_cached), ds_cached
        c = self.circuit
        rec_ab = self.add_vecs(a, b)
        rec_bd = self.add_vecs(b, d)
        rec_lhs = self.add_vecs(rec_ab.sum_bits, d)
        rec_rhs = self.add_vecs(a, rec_bd.sum_bits)

        eq_sum: list[int] = []
        ds_line: int | None = None
        dt_line: int | None = None

        for k in range(self.width):
            ak, bk, dk = a[k], b[k], d[k]
            c1k, c2k = rec_ab.carries[k], rec_lhs.carries[k]
            d1k, d2k = rec_bd.carries[k], rec_rhs.carries[k]
            e_all_sums = self.trace.add_lines(
                self.trace.add_lines(rec_ab.sum_gids[k], rec_lhs.sum_gids[k]),
                self.trace.add_lines(rec_bd.sum_gids[k], rec_rhs.sum_gids[k]),
            )
            if ds_line is None:
                eq_sum.append(self.trace.canonical_rewrite(e_all_sums))
                z0 = self.trace.scale(c.zero, rec_ab.sum_gids[0])
                ds_base = self.trace.local_lemma("assoc_ds", (ak, bk, dk, c1k, c2k, d1k, d2k), (z0, z0))
                dt_base = self.trace.local_lemma("assoc_dt", (ak, bk, dk, c1k, c2k, d1k, d2k), (z0, z0))
            else:
                eq_sum.append(self.trace.canonical_rewrite(self.trace.add_lines(ds_line, e_all_sums)))
                ds_base = self.trace.local_lemma("assoc_ds", (ak, bk, dk, c1k, c2k, d1k, d2k), (ds_line, dt_line))
                dt_base = self.trace.local_lemma("assoc_dt", (ak, bk, dk, c1k, c2k, d1k, d2k), (ds_line, dt_line))

            c1n_w, c2n_w = rec_ab.carries[k + 1], rec_lhs.carries[k + 1]
            d1n_w, d2n_w = rec_bd.carries[k + 1], rec_rhs.carries[k + 1]
            err_c1 = rec_ab.carry_gids[k]
            err_d1 = rec_bd.carry_gids[k]
            err_c2 = self.trace.canonical_rewrite(
                self.trace.combine(c.one, rec_lhs.carry_gids[k], c.add(dk, c2k), rec_ab.sum_gids[k]),
            )
            err_d2 = self.trace.canonical_rewrite(
                self.trace.combine(c.one, rec_rhs.carry_gids[k], c.add(ak, d2k), rec_bd.sum_gids[k]),
            )

            all_errs = self.trace.add_lines(
                self.trace.add_lines(err_c1, err_c2),
                self.trace.add_lines(err_d1, err_d2),
            )
            ds_line = self.trace.canonical_rewrite(self.trace.add_lines(ds_base, all_errs))

            xk_alg = c.add_many((ak, bk, c1k))
            yk_alg = c.add_many((bk, dk, d1k))
            c2n_alg = c.add(c.mul(xk_alg, dk), c.mul(c2k, c.add(xk_alg, dk)))
            d2n_alg = c.add(c.mul(ak, yk_alg), c.mul(d2k, c.add(ak, yk_alg)))
            dt_diff_1 = self.trace.canonical_rewrite(self.trace.combine(c1n_w, err_c2, c2n_alg, err_c1))
            dt_diff_2 = self.trace.canonical_rewrite(self.trace.combine(d1n_w, err_d2, d2n_alg, err_d1))
            dt_line = self.trace.canonical_rewrite(
                self.trace.add_lines(dt_base, self.trace.add_lines(dt_diff_1, dt_diff_2)),
            )

        assert ds_line is not None
        self._assoc_cache[key] = (list(eq_sum), ds_line)
        return eq_sum, ds_line

    def prove_complementary_cancel(self, const_val: int, var_idx: int) -> list[int]:
        """Prove Add(Const(c)*x_i, Const(c)*(1+x_i)) == Const(c) in I_ext."""
        c = self.circuit
        x = c.var(var_idx)
        nx = self.literal_bit(var_idx, True)
        nx_gid = c.gate_var_index[c.nodes[nx][1]]
        e_nx = self.trace.axiom_gate(nx_gid)
        b_x = self.trace.axiom_bool(var_idx)

        va = self.weighted_lit_vec(const_val, x)
        vb = self.weighted_lit_vec(const_val, nx)
        rec = self.add_vecs(va, vb)

        eq_lines: list[int] = []
        c_zero_line: int | None = None
        for k in range(self.width):
            bit_c = (const_val >> k) & 1
            if bit_c:
                base = self.trace.add_lines(rec.sum_gids[k], e_nx)
                c_next = self.trace.combine(c.one, rec.carry_gids[k], x, e_nx)
                c_next = self.trace.add_lines(c_next, b_x)
            else:
                base = rec.sum_gids[k]
                c_next = rec.carry_gids[k]
            if c_zero_line is not None:
                base = self.trace.add_lines(base, c_zero_line)
                c_next = self.trace.combine(c.one, c_next, c.add(va[k], vb[k]), c_zero_line)
            eq_lines.append(self.trace.canonical_rewrite(base))
            c_zero_line = self.trace.canonical_rewrite(c_next)
        return eq_lines

    def prove_const_cancellation(
        self,
        guard: int,
        z_vec: tuple[int, ...],
        const_vec: tuple[int, ...],
        eq_zc_to_c: list[int],
    ) -> list[int]:
        """From guard*(Add(Z, C) + C) in I_ext, prove guard*Z_k in I_ext for all k."""
        c = self.circuit
        rec = self.add_vecs(z_vec, const_vec)
        z_zero_lines: list[int] = []
        c_zero_line: int | None = None
        for k in range(self.width):
            zk, ck_const = z_vec[k], const_vec[k]
            base = self.trace.combine(c.one, eq_zc_to_c[k], guard, rec.sum_gids[k])
            if c_zero_line is not None:
                base = self.trace.add_lines(base, c_zero_line)
            z_zero_lines.append(self.trace.canonical_rewrite(base, opaque_atoms=(guard,)))
            c_nxt = self.trace.combine(guard, rec.carry_gids[k], ck_const, z_zero_lines[-1])
            if c_zero_line is not None:
                c_nxt = self.trace.combine(c.one, c_nxt, c.add(zk, ck_const), c_zero_line)
            c_zero_line = self.trace.canonical_rewrite(c_nxt, opaque_atoms=(guard,))
        return z_zero_lines

    def prove_add_high_bits_zero(
        self,
        a_vec: tuple[int, ...], a_btop: int, a_lines: dict[int, int],
        b_vec: tuple[int, ...], b_btop: int, b_lines: dict[int, int],
        zero_seed: int,
    ) -> tuple[int, dict[int, int], int]:
        """Prove rec = add_vecs(a, b) has bits >= max(a_btop, b_btop)+1 and carry_out in I_ext."""
        c = self.circuit
        rec = self.add_vecs(a_vec, b_vec)
        k0 = max(a_btop, b_btop)
        out_lines: dict[int, int] = {}
        la = a_lines.get(k0, zero_seed)
        lb = b_lines.get(k0, zero_seed)
        ck0 = rec.carries[k0]
        c_line = self.trace.combine(c.one, rec.carry_gids[k0], c.add(b_vec[k0], ck0), la)
        c_line = self.trace.canonical_rewrite(self.trace.combine(c.one, c_line, ck0, lb))

        for k in range(k0 + 1, self.width):
            la_k = a_lines.get(k, zero_seed)
            lb_k = b_lines.get(k, zero_seed)
            out_lines[k] = self.trace.canonical_rewrite(self.trace.add_lines(
                rec.sum_gids[k], self.trace.add_lines(c_line, self.trace.add_lines(la_k, lb_k)),
            ))
            ck = rec.carries[k]
            c_line = self.trace.combine(c.one, rec.carry_gids[k], c.add(b_vec[k], ck), la_k)
            c_line = self.trace.canonical_rewrite(self.trace.combine(c.one, c_line, ck, lb_k))
        return k0 + 1, out_lines, c_line

    def prove_chain_high_bits_zero(
        self,
        items: list[tuple[tuple[int, ...], int, dict[int, int]]],
        zero_seed: int,
    ) -> tuple[tuple[int, ...], int, dict[int, int], int]:
        """Prove chain(items) has high bits >= b_top and final carry_out in I_ext."""
        if not items:
            return (self.circuit.zero,) * self.width, 0, {}, zero_seed
        cur_vec, cur_top, cur_lines = items[0]
        last_carry = zero_seed
        for nxt_vec, nxt_top, nxt_lines in items[1:]:
            cur_top, cur_lines, last_carry = self.prove_add_high_bits_zero(
                cur_vec, cur_top, cur_lines, nxt_vec, nxt_top, nxt_lines, zero_seed,
            )
            cur_vec = self.add_vecs(cur_vec, nxt_vec).sum_bits
        return cur_vec, cur_top, cur_lines, last_carry


class CertifiedBitAlgebra:
    """High-level certified algebraic manipulations on width-bit unsigned vectors."""

    def __init__(self, builder: BitSliceBuilder) -> None:
        self.b = builder
        self.c = builder.circuit
        self.t = builder.trace
        self.w = builder.width
        self.zero_seed = self.t.zero_line()
        self._split_cache: dict[tuple[tuple[tuple[int, ...], ...], tuple[tuple[int, ...], ...]], tuple[tuple[int, ...], tuple[int, ...], list[int]]] = {}

    def zlist(self) -> list[int]:
        return [self.zero_seed] * self.w

    def pad(self, vec_small: tuple[int, ...]) -> tuple[int, ...]:
        return vec_small + (self.c.zero,) * (self.w - len(vec_small))

    def mul_const_vec(self, c_val: int, vec: tuple[int, ...]) -> tuple[int, ...]:
        shifts = [self.b.shift_left(vec, r) for r in range(self.w) if (c_val >> r) & 1]
        return self.b.build_chain(shifts)

    def prove_sum_congruence(
        self,
        guard: int,
        vecs_a: list[tuple[int, ...]],
        vecs_b: list[tuple[int, ...]],
        eqs: list[list[int]],
    ) -> tuple[tuple[int, ...], tuple[int, ...], list[int]]:
        if not vecs_a:
            z = (self.c.zero,) * self.w
            return z, z, self.zlist()
        cur_a, cur_b, cur_eq = vecs_a[0], vecs_b[0], eqs[0]
        for va, vb, eq_ab in zip(vecs_a[1:], vecs_b[1:], eqs[1:]):
            eq_1, _ = self.b.prove_add_congruence_shared(guard, cur_a, cur_b, va, cur_eq)
            eq_2, _ = self.b.prove_add_congruence_shared(guard, va, vb, cur_b, eq_ab)
            cur_a = self.b.add_vecs(cur_a, va).sum_bits
            cur_b = self.b.add_vecs(cur_b, vb).sum_bits
            cur_eq = self.b.prove_bitvec_eq_trans(eq_1, eq_2)
        return cur_a, cur_b, cur_eq

    def prove_const_add_eq(self, u: int, v: int) -> tuple[tuple[int, ...], list[int]]:
        rec = self.b.add_vecs(self.b.const_vec(u), self.b.const_vec(v))
        c_val = 0
        eq_lines: list[int] = []
        c_err: int | None = None
        for k in range(self.w):
            au, bv = (u >> k) & 1, (v >> k) & 1
            e_s = rec.sum_gids[k]
            if c_err is not None:
                e_s = self.t.add_lines(e_s, c_err)
            eq_lines.append(self.t.canonical_rewrite(e_s))
            e_c = rec.carry_gids[k]
            if c_err is not None:
                e_c = self.t.combine(self.c.one, e_c, self.c.const(au ^ bv), c_err)
            c_err = self.t.canonical_rewrite(e_c)
            c_val = (au & bv) | (c_val & (au ^ bv))
        return self.b.const_vec(u + v), eq_lines

    def prove_mul_const_of_const(self, c_val: int, b_val: int) -> tuple[tuple[int, ...], tuple[int, ...], list[int]]:
        shifts = [(self.b.const_vec(b_val << r), b_val << r)
                  for r in range(self.w) if (c_val >> r) & 1]
        if not shifts:
            z = self.b.const_vec(0)
            return z, z, self.zlist()
        cur_vec, cur_val = shifts[0]
        cur_eq = self.zlist()
        for next_cvec, next_val in shifts[1:]:
            eq1, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_vec, self.b.const_vec(cur_val), next_cvec, cur_eq,
            )
            _, eq2 = self.prove_const_add_eq(cur_val, next_val)
            cur_vec = self.b.add_vecs(cur_vec, next_cvec).sum_bits
            cur_val += next_val
            cur_eq = self.b.prove_bitvec_eq_trans(eq1, eq2)
        return cur_vec, self.b.const_vec(cur_val), cur_eq

    def prove_const_mult_of_sum(
        self, c_val: int, a_vec: tuple[int, ...], b_vec: tuple[int, ...],
    ) -> tuple[tuple[int, ...], tuple[int, ...], list[int]]:
        """Prove Mul(c, A + B) == Mul(c, A) + Mul(c, B) in I_ext."""
        rs = [r for r in range(self.w) if (c_val >> r) & 1]
        if not rs:
            z = self.b.const_vec(0)
            return z, z, self.zlist()
        rec_ab = self.b.add_vecs(a_vec, b_vec)
        sum_ab = rec_ab.sum_bits
        shifts_ab = [self.b.shift_left(sum_ab, r) for r in rs]
        shifts_a = [self.b.shift_left(a_vec, r) for r in rs]
        shifts_b = [self.b.shift_left(b_vec, r) for r in rs]

        shift_eqs: list[list[int]] = []
        shifted_sum_vecs: list[tuple[int, ...]] = []
        for r, sa_vec, sb_vec in zip(rs, shifts_a, shifts_b):
            rec_s = self.b.add_vecs(sa_vec, sb_vec)
            shifted_sum_vecs.append(rec_s.sum_bits)
            if r == 0:
                shift_eqs.append(self.zlist())
                continue
            eq_r = []
            c_eq: int | None = None
            for k in range(r):
                e_s0 = rec_s.sum_gids[k] if c_eq is None else self.t.canonical_rewrite(
                    self.t.add_lines(rec_s.sum_gids[k], c_eq),
                )
                eq_r.append(e_s0)
                c_eq = rec_s.carry_gids[k]
            for k in range(r, self.w):
                src = k - r
                e_s = self.t.add_lines(rec_s.sum_gids[k], rec_ab.sum_gids[src])
                if c_eq is not None:
                    e_s = self.t.add_lines(e_s, c_eq)
                eq_r.append(self.t.canonical_rewrite(e_s))
                e_c = self.t.add_lines(rec_s.carry_gids[k], rec_ab.carry_gids[src])
                if c_eq is not None:
                    e_c = self.t.combine(
                        self.c.one, e_c, self.c.add(a_vec[src], b_vec[src]), c_eq,
                    )
                c_eq = self.t.canonical_rewrite(e_c)
            shift_eqs.append(eq_r)

        mul_ab, _, eq_step1 = self.prove_sum_congruence(
            self.c.one, shifts_ab, shifted_sum_vecs, shift_eqs,
        )

        # Reorder chain([sa_r + sb_r]) -> add(chain(sa), chain(sb))
        sx, sy = shifts_a[0], shifts_b[0]
        cur_pair_sum = self.b.add_vecs(sx, sy).sum_bits
        cur_eq = self.zlist()
        for x_r, y_r in zip(shifts_a[1:], shifts_b[1:]):
            pair_r = self.b.add_vecs(x_r, y_r).sum_bits
            sx_sy = self.b.add_vecs(sx, sy).sum_bits
            eq_c1, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_pair_sum, sx_sy, pair_r, cur_eq,
            )
            lhs_1 = self.b.add_vecs(cur_pair_sum, pair_r).sum_bits
            eq_a1, _ = self.b.prove_associativity(sx_sy, x_r, y_r)
            eq_a2, _ = self.b.prove_associativity(sx, sy, x_r)
            eq_a3, _ = self.b.prove_associativity(sx, x_r, sy)
            eq_inner = self.b.prove_bitvec_eq_trans(eq_a2, eq_a3)
            sx_xr = self.b.add_vecs(sx, x_r).sum_bits
            eq_cong, _ = self.b.prove_add_congruence_shared(
                self.c.one,
                self.b.add_vecs(sx_sy, x_r).sum_bits,
                self.b.add_vecs(sx_xr, sy).sum_bits,
                y_r, eq_inner,
            )
            eq_a4, _ = self.b.prove_associativity(sx_xr, sy, y_r)
            eq_tot = self.b.prove_bitvec_eq_trans(eq_c1, eq_a1)
            eq_tot = self.b.prove_bitvec_eq_trans(eq_tot, eq_cong)
            eq_tot = self.b.prove_bitvec_eq_trans(eq_tot, eq_a4)
            sx = sx_xr
            sy = self.b.add_vecs(sy, y_r).sum_bits
            cur_pair_sum = lhs_1
            cur_eq = eq_tot

        final_rhs = self.b.add_vecs(sx, sy).sum_bits
        return mul_ab, final_rhs, self.b.prove_bitvec_eq_trans(eq_step1, cur_eq)

    def prove_mul_const_of_chain(
        self, c_val: int, vecs: list[tuple[int, ...]],
    ) -> tuple[tuple[int, ...], tuple[int, ...], list[int]]:
        if not vecs:
            z = self.b.const_vec(0)
            return z, z, self.zlist()
        if len(vecs) == 1:
            mv = self.mul_const_vec(c_val, vecs[0])
            return mv, mv, self.zlist()
        cur_v = vecs[0]
        cur_mul = self.mul_const_vec(c_val, vecs[0])
        cur_eq = self.zlist()
        for v in vecs[1:]:
            next_v = self.b.add_vecs(cur_v, v).sum_bits
            _, _, eq_dist = self.prove_const_mult_of_sum(c_val, cur_v, v)
            mv = self.mul_const_vec(c_val, v)
            eq_cong, _ = self.b.prove_add_congruence_shared(
                self.c.one, self.mul_const_vec(c_val, cur_v), cur_mul, mv, cur_eq,
            )
            cur_eq = self.b.prove_bitvec_eq_trans(eq_dist, eq_cong)
            cur_v = next_v
            cur_mul = self.b.add_vecs(cur_mul, mv).sum_bits
        return self.mul_const_vec(c_val, cur_v), cur_mul, cur_eq

    def prove_wlit_add(self, u: int, v: int, lit: int) -> tuple[tuple[int, ...], list[int]]:
        b_lit = self.t.axiom_bool(self.c.nodes[lit][1]) if self.c.nodes[lit][0] == "var" else self.zero_seed
        wu = self.b.weighted_lit_vec(u, lit)
        wv = self.b.weighted_lit_vec(v, lit)
        rec = self.b.add_vecs(wu, wv)
        c_bit = 0
        eq_l: list[int] = []
        c_err: int | None = None
        for k in range(self.w):
            au, bv = (u >> k) & 1, (v >> k) & 1
            e_s = rec.sum_gids[k]
            if c_err is not None:
                e_s = self.t.add_lines(e_s, c_err)
            eq_l.append(self.t.canonical_rewrite(e_s))
            e_c = rec.carry_gids[k]
            if (au & bv) ^ (c_bit & (au ^ bv)):
                e_c = self.t.add_lines(e_c, b_lit)
            if c_err is not None:
                e_c = self.t.combine(self.c.one, e_c, self.c.mul(self.c.const(au ^ bv), lit), c_err)
            c_err = self.t.canonical_rewrite(e_c)
            c_bit = (au & bv) | (c_bit & (au ^ bv))
        return self.b.weighted_lit_vec(u + v, lit), eq_l

    def prove_mul_const_of_weighted_lit(
        self, c_val: int, w_val: int, lit: int,
    ) -> tuple[tuple[int, ...], tuple[int, ...], list[int]]:
        if w_val == 0 or c_val == 0:
            z = self.b.const_vec(0)
            return z, z, self.zlist()
        shifts = [
            (self.b.shift_left(self.b.weighted_lit_vec(w_val, lit), r), w_val << r)
            for r in range(self.w) if (c_val >> r) & 1
        ]
        cur_vec, cur_w = shifts[0]
        cur_eq = self.zlist()
        for s_vec, s_w in shifts[1:]:
            eq1, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_vec, self.b.weighted_lit_vec(cur_w, lit), s_vec, cur_eq,
            )
            _, eq2 = self.prove_wlit_add(cur_w, s_w, lit)
            cur_vec = self.b.add_vecs(cur_vec, s_vec).sum_bits
            cur_w += s_w
            cur_eq = self.b.prove_bitvec_eq_trans(eq1, eq2)
        return cur_vec, self.b.weighted_lit_vec(cur_w, lit), cur_eq

    def prove_same_lit_collapse(
        self, weights: list[int], vecs: list[tuple[int, ...]], lit: int,
    ) -> tuple[tuple[int, ...], int, list[int]]:
        if not weights:
            z = self.b.const_vec(0)
            return z, 0, self.zlist()
        cur_w, cur_vec = weights[0], vecs[0]
        cur_eq = self.zlist()
        for wn, vn in zip(weights[1:], vecs[1:]):
            eq1, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_vec, self.b.weighted_lit_vec(cur_w, lit), vn, cur_eq,
            )
            _, eq2 = self.prove_wlit_add(cur_w, wn, lit)
            cur_vec = self.b.add_vecs(cur_vec, vn).sum_bits
            cur_w += wn
            cur_eq = self.b.prove_bitvec_eq_trans(eq1, eq2)
        return self.b.weighted_lit_vec(cur_w, lit), cur_w, cur_eq

    def prove_chain_split(
        self, items_a: list[tuple[int, ...]], items_b: list[tuple[int, ...]],
    ) -> tuple[tuple[int, ...], tuple[int, ...], list[int]]:
        if not items_a:
            cb = self.b.build_chain(items_b)
            return cb, cb, self.zlist()
        if not items_b:
            ca = self.b.build_chain(items_a)
            return ca, ca, self.zlist()
        skey = (tuple(items_a), tuple(items_b))
        if skey in self._split_cache:
            rf, rr, eq_s = self._split_cache[skey]
            return rf, rr, list(eq_s)
        ca = self.b.build_chain(items_a)
        cur_full = self.b.add_vecs(ca, items_b[0]).sum_bits
        cur_b = items_b[0]
        cur_eq = self.zlist()
        for vb in items_b[1:]:
            eq_c, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_full, self.b.add_vecs(ca, cur_b).sum_bits, vb, cur_eq,
            )
            eq_a, _ = self.b.prove_associativity(ca, cur_b, vb)
            cur_eq = self.b.prove_bitvec_eq_trans(eq_c, eq_a)
            cur_full = self.b.add_vecs(cur_full, vb).sum_bits
            cur_b = self.b.add_vecs(cur_b, vb).sum_bits
        rhs_sum = self.b.add_vecs(ca, cur_b).sum_bits
        self._split_cache[skey] = (cur_full, rhs_sum, list(cur_eq))
        return cur_full, rhs_sum, cur_eq

    def prove_chain_comm_pair(
        self, a_vec: tuple[int, ...], b_vec: tuple[int, ...], c_vec: tuple[int, ...],
    ) -> list[int]:
        eq1, _ = self.b.prove_associativity(a_vec, b_vec, c_vec)
        eq2, _ = self.b.prove_associativity(a_vec, c_vec, b_vec)
        return self.b.prove_bitvec_eq_trans(eq1, eq2)

    def prove_chain_reorder(
        self, src: list[tuple[int, ...]], dst: list[tuple[int, ...]],
    ) -> list[int]:
        if len(src) <= 1:
            return self.zlist()
        cur = list(src)
        cur_eq = self.zlist()
        for target_pos, target_vec in enumerate(dst):
            abs_idx = target_pos + cur[target_pos:].index(target_vec)
            if abs_idx == target_pos:
                continue
            prefix = cur[:target_pos]
            middle = cur[target_pos:abs_idx]
            x = cur[abs_idx]
            tail = cur[abs_idx + 1:]
            if len(middle) == 1:
                if not prefix:
                    step_eq = self.zlist()
                else:
                    step_eq = self.prove_chain_comm_pair(
                        self.b.build_chain(prefix), middle[0], x,
                    )
            elif not prefix:
                _, _, step_eq = self.prove_chain_split([x], middle)
            else:
                cp = self.b.build_chain(prefix)
                cb = self.b.build_chain(middle)
                _, _, eq_pb = self.prove_chain_split(prefix, middle)
                eq_pb_x, _ = self.b.prove_add_congruence_shared(
                    self.c.one,
                    self.b.build_chain(prefix + middle),
                    self.b.add_vecs(cp, cb).sum_bits,
                    x,
                    eq_pb,
                )
                eq_comm = self.prove_chain_comm_pair(cp, cb, x)
                _, _, eq_pxb = self.prove_chain_split(prefix + [x], middle)
                step_eq = self.b.prove_bitvec_eq_trans(
                    self.b.prove_bitvec_eq_trans(eq_pb_x, eq_comm),
                    eq_pxb,
                )

            v_lhs = self.b.build_chain(prefix + middle + [x])
            v_rhs = self.b.build_chain(prefix + [x] + middle)
            for rem_v in tail:
                step_eq, _ = self.b.prove_add_congruence_shared(
                    self.c.one, v_lhs, v_rhs, rem_v, step_eq,
                )
                v_lhs = self.b.add_vecs(v_lhs, rem_v).sum_bits
                v_rhs = self.b.add_vecs(v_rhs, rem_v).sum_bits
            cur = prefix + [x] + middle + tail
            cur_eq = self.b.prove_bitvec_eq_trans(cur_eq, step_eq)
        assert cur == dst
        return cur_eq

    def prove_grouped_chain(self, groups: list[list[tuple[int, ...]]]) -> list[int]:
        """Prove chain(sum of groups) == chain([chain(g) for g in groups])."""
        if len(groups) <= 1:
            return self.zlist()
        cur_flat = list(groups[0])
        cur_gvec = self.b.build_chain(cur_flat)
        eq_acc = self.zlist()
        for grp in groups[1:]:
            gv = self.b.build_chain(grp)
            eq_c, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_gvec, self.b.build_chain(cur_flat), gv, eq_acc,
            )
            _, _, eq_sp = self.prove_chain_split(cur_flat, grp)
            eq_acc = self.b.prove_bitvec_eq_trans(eq_c, eq_sp)
            cur_gvec = self.b.add_vecs(cur_gvec, gv).sum_bits
            cur_flat.extend(grp)
        return eq_acc

    def prove_const_sum_eq(self, vals: list[int]) -> tuple[tuple[int, ...], list[int]]:
        if not vals:
            return self.b.const_vec(0), self.zlist()
        cur_v = vals[0]
        cur_vec = self.b.const_vec(cur_v)
        cur_eq = self.zlist()
        for nv in vals[1:]:
            ncv = self.b.const_vec(nv)
            eq1, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_vec, self.b.const_vec(cur_v), ncv, cur_eq,
            )
            _, eq2 = self.prove_const_add_eq(cur_v, nv)
            cur_vec = self.b.add_vecs(cur_vec, ncv).sum_bits
            cur_v += nv
            cur_eq = self.b.prove_bitvec_eq_trans(eq1, eq2)
        return cur_vec, cur_eq

    def prove_padded_chain_eq(
        self,
        r_builder: BitSliceBuilder,
        term_vecs_small: list[tuple[int, ...]],
        k0_row: int,
    ) -> list[int]:
        """Prove build_chain([pad(v) for v in small]) == pad(r_builder.build_chain(small))."""
        w_row = r_builder.width
        assert k0_row + len(term_vecs_small) < w_row
        if len(term_vecs_small) <= 1:
            return self.zlist()

        cur_s = term_vecs_small[0]
        cur_f = self.pad(cur_s)
        cur_top_s = k0_row
        cur_lines_s: dict[int, int] = {}
        cur_eq_f = self.zlist()

        for sv in term_vecs_small[1:]:
            fv = self.pad(sv)
            # 1. Congruence on global width: cur_f + fv == pad(cur_s) + fv
            eq_cong, _ = self.b.prove_add_congruence_shared(
                self.c.one, cur_f, self.pad(cur_s), fv, cur_eq_f,
            )
            # 2. Prove rec_s = r_builder.add_vecs(cur_s, sv) has carries[w_row] in I_ext
            rec_s = r_builder.add_vecs(cur_s, sv)
            cur_top_s, cur_lines_s, c_s_out = r_builder.prove_add_high_bits_zero(
                cur_s, cur_top_s, cur_lines_s, sv, k0_row, {}, self.zero_seed,
            )
            # 3. Compare add_vecs(pad(cur_s), pad(sv)) vs pad(rec_s.sum_bits)
            rec_pad = self.b.add_vecs(self.pad(cur_s), fv)
            eq_pad_step = list(self.zlist())
            # Bits 0..w_row-1: carries and sum_bits are built identically!
            # wait: because r_builder and self.b share self.c, add_vecs on w_row vs self.w
            # creates THE EXACT SAME gates for bits 0..w_row-1 because circuit.add/mul are hash-consed!
            assert rec_pad.sum_bits[:w_row] == rec_s.sum_bits
            assert rec_pad.carries[w_row] == rec_s.carries[w_row]
            c_prop = c_s_out
            for k in range(w_row, self.w):
                # pad(rec_s)[k] is zero; rec_pad.sum_bits[k] = sum_gid + c_prop
                eq_pad_step[k] = self.t.canonical_rewrite(
                    self.t.add_lines(rec_pad.sum_gids[k], c_prop),
                )
                c_prop = self.t.canonical_rewrite(rec_pad.carry_gids[k])

            cur_eq_f = self.b.prove_bitvec_eq_trans(eq_cong, eq_pad_step)
            cur_s = rec_s.sum_bits
            cur_f = self.b.add_vecs(cur_f, fv).sum_bits
        return cur_eq_f


# ---------------------------------------------------------------------------
# BIP Predicate Builder, Farkas Extractor, and Certified Farkas Compiler
# ---------------------------------------------------------------------------

def build_bip_predicate_circuit(A: tuple[tuple[int, ...], ...],
                                b: tuple[int, ...]):
    """Compile BIP feasibility Ax <= b into an F_2 circuit with Tseitin gates."""
    m = len(A)
    n = len(A[0]) if m else 0
    circuit = F2Circuit(n)
    trace = IdealProofTrace(circuit)
    row_wires: list[int] = []

    for j in range(m):
        weights = [abs(v) for v in A[j]]
        is_neg = [v < 0 for v in A[j]]
        bj = b[j] + sum(-v for v in A[j] if v < 0)
        if bj < 0:
            row_wires.append(circuit.zero)
            continue
        k0_j = max(1, bj, sum(weights)).bit_length() + 1
        w_row = k0_j + n + 2
        rb = BitSliceBuilder(circuit, trace, w_row)
        tvecs = [
            rb.weighted_lit_vec(weights[i], rb.literal_bit(i, is_neg[i]))
            for i in range(n) if weights[i]
        ]
        lhs = rb.build_chain(tvecs)
        comp_vec = rb.const_vec(((1 << w_row) - 1) - bj)
        diff_rec = rb.add_vecs(lhs, comp_vec)
        t_j, _ = rb._gate("not", diff_rec.carries[w_row])
        row_wires.append(t_j)

    if not row_wires:
        target_wire = circuit.one
    else:
        target_wire = row_wires[0]
        dummy = BitSliceBuilder(circuit, trace, 1)
        for w in row_wires[1:]:
            target_wire, _ = dummy._gate("and", target_wire, w)

    return circuit, trace, target_wire, circuit.semantic_of(target_wire), row_wires


def find_exact_farkas_multipliers(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
) -> tuple[int, ...] | None:
    """Return integer Farkas vector lambda >= 0 proving {Ax<=b, 0<=x<=1} infeasible."""
    m = len(A)
    if m == 0:
        return None
    total = m + n
    lp_rows = []
    lp_rhs = []
    for i in range(n):
        row = [-Fraction(A[j][i]) for j in range(m)] + [
            Fraction(-1) if idx == i else Fraction(0) for idx in range(n)
        ]
        lp_rows.append(tuple(row))
        lp_rhs.append(Fraction(0))
    lp_rows.append(tuple([Fraction(1)] * m + [Fraction(0)] * n))
    lp_rhs.append(Fraction(1))
    cost = tuple(Fraction(b[j]) for j in range(m)) + tuple(Fraction(1) for _ in range(n))
    lp = LPInstance(c=cost, A=tuple(lp_rows), b=tuple(lp_rhs), n=total)
    try:
        res = ExactSimplexSolver().solve_lp(lp)
    except ValueError:
        return None
    if res.status != "optimal" or res.objective >= 0:
        return None
    y_frac = [Fraction(res.x[j]) for j in range(m)]
    den = 1
    for yf in y_frac:
        den = lcm(den, yf.denominator)
    lam = [int(yf * den) for yf in y_frac]
    g = 0
    for v in lam:
        g = gcd(g, v)
    if g > 1:
        lam = [v // g for v in lam]
    gap = sum(min(0, sum(lam[j] * A[j][i] for j in range(m))) for i in range(n)) - sum(
        lam[j] * b[j] for j in range(m)
    )
    if gap <= 0:
        return None
    return tuple(lam)


def _prove_and_tree_implies_rows(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    t_wire: int,
    row_wires: list[int],
    and_gids: list[int],
) -> list[int]:
    """Return lines proving t_wire*(1 + row_wires[j]) in I_ext for each j."""
    m = len(row_wires)
    if m == 1:
        return [trace.canonical_rewrite(trace.axiom_bool(circuit.nodes[t_wire][1]))]
    prefix_wires = [row_wires[0]] + [circuit.gates[gid][2] for gid in and_gids]
    req: list[int | None] = [None] * m
    cur_line = trace.canonical_rewrite(trace.axiom_bool(circuit.nodes[t_wire][1]))
    for k in range(len(and_gids) - 1, -1, -1):
        pk = prefix_wires[k]
        wk = row_wires[k + 1]
        pnxt = prefix_wires[k + 1]
        e_and = trace.axiom_gate(and_gids[k])
        t_prod = trace.rewrite(
            trace.combine(circuit.one, cur_line, t_wire, e_and),
            circuit.add(t_wire, circuit.mul(t_wire, circuit.mul(pk, wk))),
            opaque_atoms=(t_wire, pk, wk, pnxt),
        )
        req[k + 1] = trace.rewrite(
            trace.combine(
                circuit.add(circuit.one, wk), t_prod,
                circuit.mul(t_wire, pk), trace.axiom_bool(circuit.nodes[wk][1]),
            ),
            circuit.add(t_wire, circuit.mul(t_wire, wk)),
            opaque_atoms=(t_wire, pk, wk),
        )
        cur_line = trace.rewrite(
            trace.combine(
                circuit.add(circuit.one, pk), t_prod,
                circuit.mul(t_wire, wk), trace.axiom_bool(circuit.nodes[pk][1]),
            ),
            circuit.add(t_wire, circuit.mul(t_wire, pk)),
            opaque_atoms=(t_wire, pk, wk),
        )
    req[0] = cur_line
    return [r for r in req if r is not None]


def compile_farkas_ideal_certificate(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
    lam: tuple[int, ...],
) -> dict | None:
    """Construct verified F_2 Boolean-ideal multipliers for an LP-infeasible BIP."""
    m = len(A)
    if (len(b) != m or len(lam) != m
            or any(len(row) != n for row in A)
            or any(value < 0 for value in lam)):
        return None
    l_ta = [sum(lam[j] * A[j][i] for j in range(m)) for i in range(n)]
    gap = sum(min(0, v) for v in l_ta) - sum(lam[j] * b[j] for j in range(m))
    if gap <= 0:
        return None

    for j in range(m):
        if b[j] + sum(-v for v in A[j] if v < 0) < 0:
            circuit = F2Circuit(n)
            trace = IdealProofTrace(circuit)
            return {
                "circuit": circuit,
                "trace": trace,
                "trace_verified": True,
                "target_wire": circuit.zero,
                "target_sem": circuit.zero,
                "input_multipliers": [circuit.zero] * n,
                "total_gates": 0,
                "trace_lines": 0,
            }

    row_info_raw = []
    pos_tot = [0] * n
    neg_tot = [0] * n
    rhs_tot = 0
    max_val = gap
    per_row_k0: list[int] = []
    per_row_w: list[int] = []

    for j in range(m):
        bj = b[j] + sum(-v for v in A[j] if v < 0)
        weights = [abs(v) for v in A[j]]
        row_info_raw.append((weights, [v < 0 for v in A[j]], bj))
        k0_j = max(1, bj, sum(weights)).bit_length() + 1
        w_row_j = k0_j + n + 2
        per_row_k0.append(k0_j)
        per_row_w.append(w_row_j)
        max_val = max(max_val, bj, sum(weights))
        if lam[j] > 0:
            rhs_tot += lam[j] * bj
            for i in range(n):
                if A[j][i] > 0:
                    pos_tot[i] += lam[j] * A[j][i]
                elif A[j][i] < 0:
                    neg_tot[i] += lam[j] * (-A[j][i])

    min_tot = sum(min(pos_tot[i], neg_tot[i]) for i in range(n))
    max_val = max(
        max_val,
        rhs_tot + gap + sum(max(pos_tot[i], neg_tot[i]) for i in range(n)) + min_tot,
    )
    b_safe = max_val.bit_length() + 2
    max_w_shifted = max(
        (per_row_w[j] + lam[j].bit_length() for j in range(m) if lam[j] > 0),
        default=b_safe,
    )
    max_shifts = max((lam[j].bit_length() for j in range(m) if lam[j] > 0), default=0)
    width = max(b_safe, max_w_shifted) + max_shifts + n + m + 4

    circuit = F2Circuit(n)
    trace = IdealProofTrace(circuit)
    builder = BitSliceBuilder(circuit, trace, width)
    alg = CertifiedBitAlgebra(builder)

    # Step 1: Build row predicates T_j and slacks s_j at per-row safe width W_row_j
    row_wires: list[int] = []
    row_data = []
    for j, (weights, is_neg, bj) in enumerate(row_info_raw):
        w_row = per_row_w[j]
        rb = BitSliceBuilder(circuit, trace, w_row)
        tvecs_small = []
        tvecs_full = []
        for i in range(n):
            if weights[i]:
                lit = builder.literal_bit(i, is_neg[i])
                sv = rb.weighted_lit_vec(weights[i], lit)
                tvecs_small.append(sv)
                tvecs_full.append(alg.pad(sv))
        lhs_small = rb.build_chain(tvecs_small)
        comp_vec_small = rb.const_vec(((1 << w_row) - 1) - bj)
        diff_rec_small = rb.add_vecs(lhs_small, comp_vec_small)
        t_j, t_gid = builder._gate("not", diff_rec_small.carries[w_row])
        slack_bits_small = []
        slack_not_gids = []
        for dbit in diff_rec_small.sum_bits:
            sbit, sgid = builder._gate("not", dbit)
            slack_bits_small.append(sbit)
            slack_not_gids.append(sgid)
        row_wires.append(t_j)
        row_data.append((
            per_row_k0[j], w_row, rb, tvecs_small, tvecs_full,
            lhs_small, comp_vec_small, diff_rec_small,
            tuple(slack_bits_small), slack_not_gids, bj, t_j, t_gid,
        ))

    t_wire = row_wires[0]
    t_and_gids = []
    for w in row_wires[1:]:
        t_wire, agid = builder._gate("and", t_wire, w)
        t_and_gids.append(agid)

    t_implies_row = _prove_and_tree_implies_rows(
        circuit, trace, t_wire, row_wires, t_and_gids,
    )

    # Step 2: For each active row j, prove t_wire*(L_j + s_j == B_j) on global width
    pos_items: list[list[tuple[int, tuple[int, ...]]]] = [[] for _ in range(n)]
    neg_items: list[list[tuple[int, tuple[int, ...]]]] = [[] for _ in range(n)]
    slack_items: list[tuple[tuple[int, ...], int]] = []  # (vec, b_top)

    all_row_lhs_vecs: list[tuple[int, ...]] = []
    all_row_rhs_vecs: list[tuple[int, ...]] = []
    all_row_eq_lines: list[list[int]] = []
    per_row_flat_items: list[tuple[int, ...]] = []
    row_group_counts: list[int] = []

    for j in range(m):
        if lam[j] == 0:
            continue
        (k0_j, w_row, rb, tvecs_small, tvecs_full,
         lhs_small, comp_vec_small, diff_rec_small,
         slack_small, slack_not_gids, bj, _, t_gid) = row_data[j]

        e_not = trace.axiom_gate(t_gid)
        t_carry0 = trace.canonical_rewrite(
            trace.combine(t_wire, e_not, circuit.one, t_implies_row[j]),
            opaque_atoms=(t_wire,),
        )

        rec_ds = rb.add_vecs(diff_rec_small.sum_bits, slack_small)
        ds_is_ones: list[int] = []
        c_ds_zero: int | None = None
        for k in range(w_row):
            e_snot = trace.axiom_gate(slack_not_gids[k])
            line_1 = trace.add_lines(rec_ds.sum_gids[k], e_snot)
            dk = diff_rec_small.sum_bits[k]
            c_nxt = trace.combine(circuit.one, rec_ds.carry_gids[k], dk, e_snot)
            c_nxt = trace.add_lines(c_nxt, trace.axiom_bool(circuit.nodes[dk][1]))
            if c_ds_zero is not None:
                line_1 = trace.add_lines(line_1, c_ds_zero)
                c_nxt = trace.combine(
                    circuit.one, c_nxt,
                    circuit.add(dk, slack_small[k]), c_ds_zero,
                )
            ds_is_ones.append(trace.canonical_rewrite(line_1))
            c_ds_zero = trace.canonical_rewrite(c_nxt)
        assert c_ds_zero is not None

        rec_ls_small = rb.add_vecs(lhs_small, slack_small)
        rec_e_rhs = rb.add_vecs(rec_ls_small.sum_bits, comp_vec_small)
        assoc_eq, assoc_ds_out = rb.prove_associativity(slack_small, lhs_small, comp_vec_small)
        erhs_is_ones = [
            trace.canonical_rewrite(
                trace.combine(t_wire, ae, t_wire, oline),
                opaque_atoms=(t_wire,),
            )
            for ae, oline in zip(assoc_eq, ds_is_ones)
        ]

        u_vec_small = rec_ls_small.sum_bits
        c_erhs_zero = trace.scale(circuit.zero, t_carry0)
        u_eq_bj_small: list[int] = []
        for k in range(w_row):
            args = (u_vec_small[k], comp_vec_small[k], rec_e_rhs.carries[k],
                    rec_e_rhs.sum_bits[k], rec_e_rhs.carries[k + 1], t_wire)
            prems = (rec_e_rhs.sum_gids[k], rec_e_rhs.carry_gids[k],
                     erhs_is_ones[k], c_erhs_zero)
            u_eq_bj_small.append(trace.canonical_rewrite(trace.local_lemma("comp_eq_bit", args, prems), opaque_atoms=(t_wire,)))
            c_erhs_zero = trace.canonical_rewrite(trace.local_lemma("comp_eq_carry", args, prems), opaque_atoms=(t_wire,))

        lhs_full = alg.pad(lhs_small)
        slack_full = alg.pad(slack_small)
        rec_ls_full = builder.add_vecs(lhs_full, slack_full)
        assert rec_ls_full.sum_bits[:w_row] == u_vec_small
        assert rec_ls_full.carries[w_row] == rec_ls_small.carries[w_row]

        t_ls_carry0 = trace.canonical_rewrite(trace.add_lines(
            trace.scale(t_wire, assoc_ds_out),
            trace.add_lines(
                trace.scale(t_wire, c_ds_zero),
                trace.add_lines(t_carry0, c_erhs_zero),
            ),
        ), opaque_atoms=(t_wire,))
        u_eq_bj_full = list(u_eq_bj_small)
        c_pad = t_ls_carry0
        for k in range(w_row, width):
            u_eq_bj_full.append(trace.canonical_rewrite(
                trace.combine(t_wire, rec_ls_full.sum_gids[k], circuit.one, c_pad),
                opaque_atoms=(t_wire,),
            ))
            c_pad = trace.canonical_rewrite(
                trace.scale(t_wire, rec_ls_full.carry_gids[k]),
                opaque_atoms=(t_wire,),
            )

        eq_pad_chain = alg.prove_padded_chain_eq(rb, tvecs_small, k0_j)
        lhs_chain_full = builder.build_chain(tvecs_full)
        eq_l_pad_cong, _ = builder.prove_add_congruence_shared(
            t_wire, lhs_chain_full, lhs_full, slack_full,
            [trace.canonical_rewrite(trace.scale(t_wire, ln), opaque_atoms=(t_wire,)) for ln in eq_pad_chain],
        )
        eq_ls_bj = builder.prove_bitvec_eq_trans(eq_l_pad_cong, u_eq_bj_full)

        # Scale row j by lam[j]
        c_val = lam[j]
        rs = [r for r in range(width) if (c_val >> r) & 1]
        u_shifts = [builder.shift_left(builder.add_vecs(lhs_chain_full, slack_full).sum_bits, r) for r in rs]
        b_shifts = [builder.shift_left(builder.const_vec(bj), r) for r in rs]
        sh_eqs = [[alg.zero_seed] * r + eq_ls_bj[:width - r] for r in rs]
        _, _, eq_ub = alg.prove_sum_congruence(t_wire, u_shifts, b_shifts, sh_eqs)
        _, const_lb_v, eq_bc = alg.prove_mul_const_of_const(c_val, bj)
        eq_mul_u_const = builder.prove_bitvec_eq_trans(
            eq_ub, [trace.canonical_rewrite(trace.scale(t_wire, ln), opaque_atoms=(t_wire,)) for ln in eq_bc],
        )

        _, _, eq_dist_ls = alg.prove_const_mult_of_sum(c_val, lhs_chain_full, slack_full)
        _, _, eq_l_dist = alg.prove_mul_const_of_chain(c_val, tvecs_full)

        term_muls = [alg.mul_const_vec(c_val, tv) for tv in tvecs_full]
        scaled_wlits = []
        wlit_eqs = []
        weights_j, is_neg_j, _ = row_info_raw[j]
        active_indices = [i for i in range(n) if weights_j[i]]
        for idx_t, i in enumerate(active_indices):
            lit = builder.literal_bit(i, is_neg_j[i])
            mv, wv, eq_w = alg.prove_mul_const_of_weighted_lit(c_val, weights_j[i], lit)
            assert mv == term_muls[idx_t]
            scaled_wlits.append(wv)
            wlit_eqs.append(eq_w)
            scaled_w = c_val * weights_j[i]
            if is_neg_j[i]:
                neg_items[i].append((scaled_w, wv))
            else:
                pos_items[i].append((scaled_w, wv))

        _, sum_wlits, eq_wlits = alg.prove_sum_congruence(circuit.one, term_muls, scaled_wlits, wlit_eqs)
        eq_l_to_wlits = builder.prove_bitvec_eq_trans(eq_l_dist, eq_wlits)
        slack_shift_items = [
            (builder.shift_left(slack_full, r), w_row + r, {}) for r in rs
        ]
        mul_s, s_top, s_high_lines, _ = builder.prove_chain_high_bits_zero(
            slack_shift_items, alg.zero_seed,
        )
        slack_items.append((mul_s, s_top, s_high_lines))

        eq_ls_sep, _ = builder.prove_add_congruence_shared(
            circuit.one, alg.mul_const_vec(c_val, lhs_chain_full), sum_wlits, mul_s, eq_l_to_wlits,
        )
        eq_row_full = builder.prove_bitvec_eq_trans(
            [trace.scale(t_wire, ln) for ln in builder.prove_bitvec_eq_trans(eq_dist_ls, eq_ls_sep)],
            eq_mul_u_const,
        )
        row_items = scaled_wlits + [mul_s]
        per_row_flat_items.extend(row_items)
        row_group_counts.append(len(row_items))
        all_row_lhs_vecs.append(builder.build_chain(row_items))
        all_row_rhs_vecs.append(const_lb_v)
        all_row_eq_lines.append(eq_row_full)

    # Step 3: Aggregate rows & regroup terms by variable
    _, _, eq_sum_rows = alg.prove_sum_congruence(
        t_wire, all_row_lhs_vecs, all_row_rhs_vecs, all_row_eq_lines,
    )
    active_b_vals = [lam[j] * row_info_raw[j][2] for j in range(m) if lam[j] > 0]
    _, eq_r_to_const = alg.prove_const_sum_eq(active_b_vals)
    eq_rows_to_const = builder.prove_bitvec_eq_trans(
        eq_sum_rows, [trace.scale(t_wire, ln) for ln in eq_r_to_const],
    )

    row_groups = []
    off = 0
    for cnt in row_group_counts:
        row_groups.append(per_row_flat_items[off:off + cnt])
        off += cnt
    eq_group_to_flat = alg.prove_grouped_chain(row_groups)

    ordered_src: list[tuple[int, ...]] = []
    src_groups: list[list[tuple[int, ...]]] = []
    for i in range(n):
        pv = [v for _, v in pos_items[i]]
        nv = [v for _, v in neg_items[i]]
        if pv or nv:
            ordered_src.extend(pv + nv)
            src_groups.append(pv + nv)
    s_vecs_only = [v for v, _, _ in slack_items]
    ordered_src.extend(s_vecs_only)
    if s_vecs_only:
        src_groups.append(s_vecs_only)

    eq_flat_reorder = alg.prove_chain_reorder(per_row_flat_items, ordered_src)
    eq_ordered_to_const = builder.prove_bitvec_eq_trans(
        [trace.scale(t_wire, ln) for ln in builder.prove_bitvec_eq_trans(eq_group_to_flat, eq_flat_reorder)],
        eq_rows_to_const,
    )
    eq_src_grouped = alg.prove_grouped_chain(src_groups)

    # Step 4: Cancel complementary variable literals
    block_vecs_src: list[tuple[int, ...]] = []
    block_vecs_dst: list[tuple[int, ...]] = []
    block_eqs: list[list[int]] = []
    merged_var_terms: list[tuple[tuple[int, ...], int, dict[int, int]]] = []
    merged_const_vals: list[int] = []
    dst_flat_groups: list[list[tuple[int, ...]]] = []

    for i in range(n):
        pw = [w for w, _ in pos_items[i]]
        pv = [v for _, v in pos_items[i]]
        nw = [w for w, _ in neg_items[i]]
        nv = [v for _, v in neg_items[i]]
        if not pw and not nw:
            continue
        x_lit = builder.literal_bit(i, False)
        nx_lit = builder.literal_bit(i, True)
        p_vec, p_tot, eq_p = alg.prove_same_lit_collapse(pw, pv, x_lit)
        n_vec, n_tot, eq_n = alg.prove_same_lit_collapse(nw, nv, nx_lit)
        grp_chain = builder.build_chain(pv + nv)

        if p_tot == 0:
            block_vecs_src.append(grp_chain)
            block_vecs_dst.append(n_vec)
            block_eqs.append(eq_n)
            merged_var_terms.append((n_vec, b_safe, {}))
            dst_flat_groups.append([n_vec])
        elif n_tot == 0:
            block_vecs_src.append(grp_chain)
            block_vecs_dst.append(p_vec)
            block_eqs.append(eq_p)
            merged_var_terms.append((p_vec, b_safe, {}))
            dst_flat_groups.append([p_vec])
        else:
            _, _, eq_sp_pn = alg.prove_chain_split(pv, nv)
            eq_pn, _ = builder.prove_add_congruence_shared(
                circuit.one, builder.build_chain(pv), p_vec, builder.build_chain(nv), eq_p,
            )
            eq_pn2, _ = builder.prove_add_congruence_shared(
                circuit.one, builder.build_chain(nv), n_vec, p_vec, eq_n,
            )
            eq_grp_pn = builder.prove_bitvec_eq_trans(
                eq_sp_pn, builder.prove_bitvec_eq_trans(eq_pn, eq_pn2),
            )
            min_i = min(p_tot, n_tot)
            diff_i = abs(p_tot - n_tot)
            cmin_vec = builder.const_vec(min_i)
            eq_cancel = builder.prove_complementary_cancel(min_i, i)
            if p_tot >= n_tot:
                mx = builder.weighted_lit_vec(min_i, x_lit)
                dx = builder.weighted_lit_vec(diff_i, x_lit)
                _, _, eq_p_sp = alg.prove_same_lit_collapse([min_i, diff_i], [mx, dx], x_lit)
                eq_s1, _ = builder.prove_add_congruence_shared(
                    circuit.one, p_vec, builder.add_vecs(mx, dx).sum_bits, n_vec, eq_p_sp,
                )
                eq_s2 = alg.prove_chain_comm_pair(mx, dx, n_vec)
                eq_s3, _ = builder.prove_add_congruence_shared(
                    circuit.one, builder.add_vecs(mx, n_vec).sum_bits, cmin_vec, dx, eq_cancel,
                )
                if diff_i > 0:
                    dst_vec = builder.add_vecs(cmin_vec, dx).sum_bits
                    merged_var_terms.append((dx, b_safe, {}))
                    dst_flat_groups.append([cmin_vec, dx])
                else:
                    _, eq_s4 = alg.prove_const_add_eq(min_i, 0)
                    eq_s3 = builder.prove_bitvec_eq_trans(eq_s3, eq_s4)
                    dst_vec = cmin_vec
                    dst_flat_groups.append([cmin_vec])
            else:
                mnx = builder.weighted_lit_vec(min_i, nx_lit)
                dnx = builder.weighted_lit_vec(diff_i, nx_lit)
                _, _, eq_n_sp = alg.prove_same_lit_collapse([min_i, diff_i], [mnx, dnx], nx_lit)
                eq_s1, _ = builder.prove_add_congruence_shared(
                    circuit.one, n_vec, builder.add_vecs(mnx, dnx).sum_bits, p_vec, eq_n_sp,
                )
                eq_s2, _ = builder.prove_associativity(p_vec, mnx, dnx)
                eq_s3, _ = builder.prove_add_congruence_shared(
                    circuit.one, builder.add_vecs(p_vec, mnx).sum_bits, cmin_vec, dnx, eq_cancel,
                )
                dst_vec = builder.add_vecs(cmin_vec, dnx).sum_bits
                merged_var_terms.append((dnx, b_safe, {}))
                dst_flat_groups.append([cmin_vec, dnx])
            eq_full_i = builder.prove_bitvec_eq_trans(
                eq_grp_pn,
                builder.prove_bitvec_eq_trans(eq_s1, builder.prove_bitvec_eq_trans(eq_s2, eq_s3)),
            )
            block_vecs_src.append(grp_chain)
            block_vecs_dst.append(dst_vec)
            block_eqs.append(eq_full_i)
            merged_const_vals.append(min_i)

    if s_vecs_only:
        sc = builder.build_chain(s_vecs_only)
        block_vecs_src.append(sc)
        block_vecs_dst.append(sc)
        block_eqs.append(alg.zlist())
        dst_flat_groups.append(s_vecs_only)

    _, _, eq_src_to_dst = alg.prove_sum_congruence(circuit.one, block_vecs_src, block_vecs_dst, block_eqs)
    eq_dst_to_flat = alg.prove_grouped_chain(dst_flat_groups)

    u_term_items = merged_var_terms + slack_items
    u_vecs_only = [v for v, _, _ in u_term_items]
    c_vecs_only = [builder.const_vec(v) for v in merged_const_vals]
    cur_df = [v for grp in dst_flat_groups for v in grp]
    eq_df_reorder = alg.prove_chain_reorder(cur_df, u_vecs_only + c_vecs_only)
    _, _, eq_uc_split = alg.prove_chain_split(u_vecs_only, c_vecs_only)

    u_vec, u_btop, u_high_lines, _ = builder.prove_chain_high_bits_zero(u_term_items, alg.zero_seed)
    _, eq_c_const = alg.prove_const_sum_eq(merged_const_vals)
    eq_u_plus_c, _ = builder.prove_add_congruence_shared(
        circuit.one, builder.build_chain(c_vecs_only), builder.const_vec(min_tot), u_vec, eq_c_const,
    )

    eq_u_min_rhs = builder.prove_bitvec_eq_trans(
        [trace.scale(t_wire, ln) for ln in builder.prove_bitvec_eq_trans(
            builder.prove_bitvec_eq_trans(
                builder.prove_bitvec_eq_trans(eq_src_grouped, eq_src_to_dst),
                builder.prove_bitvec_eq_trans(eq_dst_to_flat, eq_df_reorder),
            ),
            builder.prove_bitvec_eq_trans(eq_uc_split, eq_u_plus_c),
        )],
        eq_ordered_to_const,
    )

    # Step 5: min_tot = rhs_tot + gap -> (U + gap) + rhs_tot == rhs_tot -> U + gap == 0
    gap_vec = builder.const_vec(gap)
    rhs_vec = builder.const_vec(rhs_tot)
    _, eq_min_split = alg.prove_const_add_eq(rhs_tot, gap)
    min_sum_vec = builder.add_vecs(rhs_vec, gap_vec).sum_bits
    eq_u_rgap_1, _ = builder.prove_add_congruence_shared(
        circuit.one, builder.const_vec(min_tot), min_sum_vec, u_vec, eq_min_split,
    )
    eq_u_rgap_2, _ = builder.prove_associativity(u_vec, gap_vec, rhs_vec)
    eq_u_gap_rhs = builder.prove_bitvec_eq_trans(
        [trace.scale(t_wire, ln) for ln in builder.prove_bitvec_eq_trans(eq_u_rgap_2, eq_u_rgap_1)],
        eq_u_min_rhs,
    )

    z_vec = builder.add_vecs(u_vec, gap_vec).sum_bits
    z_zero_lines = builder.prove_const_cancellation(t_wire, z_vec, rhs_vec, eq_u_gap_rhs)

    # Step 6: Contradict IsZero(U + gap) == 1 (under t_wire) vs IsZero(U + gap) == 0
    one_plus_iz = alg.zero_seed
    p_iz = circuit.one
    for k in range(width):
        p_nxt = circuit.mul(p_iz, circuit.add(circuit.one, z_vec[k]))
        one_plus_iz = trace.rewrite(
            trace.combine(
                circuit.add(circuit.one, z_vec[k]), one_plus_iz,
                circuit.one, z_zero_lines[k],
            ),
            circuit.add(t_wire, circuit.mul(t_wire, p_nxt)),
            opaque_atoms=(t_wire, p_iz, z_vec[k]),
        )
        p_iz = p_nxt

    rec_z = builder.add_vecs(u_vec, gap_vec)
    iz_prod_line = builder.prove_iszero_product(rec_z)
    _, _, z_carry_out_zero = builder.prove_add_high_bits_zero(
        u_vec, u_btop, u_high_lines, gap_vec, b_safe, {}, alg.zero_seed,
    )
    iz_poly = builder.is_zero_poly(z_vec)
    assert iz_poly == p_iz
    iz_in_ideal = trace.rewrite(
        trace.combine(circuit.one, iz_prod_line, iz_poly, z_carry_out_zero),
        iz_poly,
        opaque_atoms=(iz_poly, rec_z.carries[width]),
    )
    final_t_line = trace.rewrite(
        trace.combine(circuit.one, one_plus_iz, t_wire, iz_in_ideal),
        t_wire,
        opaque_atoms=(t_wire, iz_poly),
    )
    assert trace.lines[final_t_line].node == t_wire

    assert trace.verify(), "internal error: constructed ideal proof trace failed verification"

    _, q_inputs, r_gates = trace.extract_multipliers(final_t_line)
    target_sem = circuit.semantic_of(t_wire)
    input_multipliers = project_f2_to_input_multipliers(
        circuit, target_sem, q_inputs, r_gates,
    )

    return {
        "circuit": circuit,
        "trace": trace,
        "trace_verified": True,
        "target_wire": t_wire,
        "target_sem": target_sem,
        "final_line": final_t_line,
        "input_multipliers": input_multipliers,
        "total_gates": circuit.gate_count(input_multipliers + [target_sem]),
        "trace_lines": len(trace.lines),
    }
