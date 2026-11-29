import os
import tempfile
import unittest

from iplp.generators import simple_gap_bip
from iplp.records import RecordStore


class TestRecordStore(unittest.TestCase):
    def test_full_cycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = os.path.join(tmp, "records.sqlite")
            store = RecordStore(db_path=db_path)
            inst = simple_gap_bip()[0]

            sha = store.upsert_instance(inst)
            self.assertEqual(store.upsert_instance(inst), sha)

            experiment = store.start_experiment("e1", "description")
            store.add_run(experiment, inst, candidate="zero_point",
                          verdict="wrong_optimum",
                          candidate_status="optimal",
                          reference_status="optimal",
                          candidate_objective=0,
                          reference_objective=1,
                          candidate_time_ns=10, reference_time_ns=20,
                          size={"n": 1}, formulations=[])

            cid = store.add_conjecture("one round of cuts always suffices",
                                       status="open")
            store.update_conjecture(cid, "refuted", "see counterexamples")
            store.add_approach("round and fix", hypothesis="rounding works",
                               outcome="failed",
                               failure_mode="infeasible rounds")

            self.assertEqual(len(store.list_runs()), 1)
            self.assertEqual(len(store.list_runs(candidate="zero_point")), 1)
            self.assertEqual(len(store.list_runs(candidate="nope")), 0)
            self.assertEqual(store.list_conjectures()[0]["status"],
                             "refuted")
            self.assertEqual(store.list_approaches()[0]["failure_mode"],
                             "infeasible rounds")

            store.add_counterexample(
                type("E", (), {"instance_sha": sha,
                               "candidate": "zero_point",
                               "verdict": "wrong_optimum"})(),
                "/tmp/fake.meta.json")
            summary = store.summarize()
            self.assertEqual(summary["runs"], 1)
            self.assertEqual(summary["counterexamples"], 1)
            self.assertEqual(summary["conjectures"], 1)
            self.assertEqual(summary["approaches"], 1)
            store.close()

            reopened = RecordStore(db_path=db_path)
            self.assertEqual(len(reopened.list_runs()), 1)
            self.assertEqual(len(reopened.list_conjectures()), 1)
            reopened.close()


class TestInstanceDedup(unittest.TestCase):
    def test_same_instance_one_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = RecordStore(db_path=os.path.join(tmp, "r.sqlite"))
            inst = simple_gap_bip()[0]
            store.upsert_instance(inst)
            store.upsert_instance(inst)
            self.assertEqual(store.summarize()["instances"], 1)
            store.close()
