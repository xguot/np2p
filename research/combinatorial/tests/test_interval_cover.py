"""Tests for the circular-interval covering representation."""

import unittest

from iplp import interval_cover as ic


class TestWindowDpGeneral(unittest.TestCase):
    """The window DP is exact for circular-interval hypergraphs with
    arbitrary row sizes, wrapping rows, and small n."""

    def test_random_instances_match_brute_force(self):
        stats = ic.check_window_dp_general(trials=200, seed=0)
        self.assertEqual(stats["failures"], 0, msg=str(stats))
        self.assertEqual(stats["declined"], 0, msg=str(stats))
        self.assertEqual(stats["trials"], 200)

    def test_small_instance_below_window_size(self):
        rows = [(0, 1), (1, 2)]
        got = ic.bandwidth_tvd(3, rows, [1, 3, 1], [0, 1, 2], 5)
        self.assertEqual(got, 2)


class TestGuessedWindowGeneral(unittest.TestCase):
    """The guessed-chord form is exact when rows become intervals
    after deleting X."""

    def test_random_instances_match_brute_force(self):
        stats = ic.check_guessed_window_general(trials=100, seed=0)
        self.assertEqual(stats["failures"], 0, msg=str(stats))
        self.assertGreater(stats["trials"], 90)


if __name__ == "__main__":
    unittest.main()
