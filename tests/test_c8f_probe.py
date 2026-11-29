"""Tests for the C8f total-unimodularity probe."""

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EXPERIMENTS = REPO / "research" / "combinatorial" / "experiments"
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import probe_c8f_tu as probe


class DeterminantTests(unittest.TestCase):
    def test_identity_and_zero(self):
        self.assertEqual(probe.determinant([[1, 0], [0, 1]]), 1)
        self.assertEqual(probe.determinant([[1, 1], [1, 1]]), 0)

    def test_odd_cycle_has_determinant_two(self):
        for size in (3, 5, 7):
            cycle = [[1 if (column == row or column == (row + 1) % size)
                      else 0 for column in range(size)]
                     for row in range(size)]
            self.assertEqual(abs(probe.determinant(cycle)), 2,
                             f"odd cycle size {size}")

    def test_singular_odd_cycle_with_repeated_row(self):
        matrix = [[1, 1, 0], [0, 1, 1], [1, 1, 0]]
        self.assertEqual(probe.determinant(matrix), 0)


class OddHoleTests(unittest.TestCase):
    def test_k4_has_a_special_odd_cycle(self):
        """K_4 satisfies the negation of the C8f hypothesis.

        Its triangles {0,1,2}, {0,2,3}, {0,1,3} all have witness 0 on the
        cycle (1,2,3). Witnesses are not required to be distinct, so the
        corrected test must find the odd hole.
        """
        triangles = [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)]
        matrix = probe.incidence(triangles, 4)
        witness = probe.special_odd_cycle(matrix)
        self.assertIsNotNone(witness)
        rows, columns = witness
        self.assertEqual(len(rows), 3)
        self.assertEqual(len(columns), 3)

    def test_triangle_on_three_vertices_is_clean(self):
        matrix = probe.incidence([(0, 1, 2)], 3)
        self.assertIsNone(probe.special_odd_cycle(matrix))

    def test_edge_disjoint_book_is_balanced(self):
        """Three triangles sharing one vertex and nothing else is balanced."""
        triangles = [(0, 1, 2), (0, 3, 4), (0, 5, 6)]
        matrix = probe.incidence(triangles, 7)
        self.assertIsNone(probe.special_odd_cycle(matrix))

    def test_book_is_totally_unimodular(self):
        """The balanced book has no |det| >= 2 submatrix."""
        triangles = [(0, 1, 2), (0, 3, 4), (0, 5, 6)]
        matrix = probe.incidence(triangles, 7)
        self.assertIsNone(probe.tu_violation(matrix))

    def test_k4_is_not_totally_unimodular(self):
        triangles = [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)]
        matrix = probe.incidence(triangles, 4)
        violation = probe.tu_violation(matrix)
        self.assertIsNotNone(violation)
        size, _, _, value = violation
        self.assertEqual(size, 3)
        self.assertGreaterEqual(abs(value), 2)


class SweepTests(unittest.TestCase):
    def test_no_refutation_through_four_vertices(self):
        summary = probe.sweep(4)
        self.assertEqual(sum(entry["refutations"] for entry in summary), 0)
        by_n = {entry["n"]: entry for entry in summary}
        self.assertEqual(by_n[4]["balanced"], 22)

    def test_tu_implies_balanced_on_small_graphs(self):
        """Every TU triangle matrix found is odd-hole-free.

        This is Fact 2.2 of the note: TU implies no odd hole. The check is on
        the graphs with at most five vertices.
        """
        for n in (3, 4, 5):
            edges = [(a, b) for a in range(n) for b in range(a + 1, n)]
            for mask in range(1 << len(edges)):
                triangles = probe.graph_triangles(n, mask, edges)
                if not triangles:
                    continue
                matrix = probe.incidence(triangles, n)
                if probe.tu_violation(matrix) is None:
                    self.assertIsNone(probe.special_odd_cycle(matrix),
                                      f"TU but not balanced n={n} mask={mask}")


if __name__ == "__main__":
    unittest.main()
