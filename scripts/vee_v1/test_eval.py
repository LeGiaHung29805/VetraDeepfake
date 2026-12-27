import unittest

from scripts.vee_v1.evaluate import calibrate, measure_chunks, metrics


def row(key, gold, scores):
    return {
        "id": key,
        "scores": {"local": scores},
        "scope": "OK",
        "gold": gold,
        "times": {"local": 1},
        "variant": "short",
        "split": "dev",
    }


class MetricsTests(unittest.TestCase):
    def test_denominators(self):
        rows = [
            row("p", ["a"], {"a": 0.9}),
            row("m", ["b"], {"a": 0.8, "b": 0.4}),
            row("n", [], {"a": 0.7}),
            row("t", [], {"a": 0.15}),
        ]
        m = metrics(rows, "local", (0.5, 0))
        self.assertEqual(m["returned"], 3)
        self.assertEqual(m["correct"], 1)
        self.assertEqual(m["precision"], 1 / 3)
        self.assertEqual(m["recall"], 1 / 2)
        self.assertEqual(m["false_returns"], 1)
        self.assertEqual(m["top3"], 2)
        self.assertEqual(m["wrong"], 1)

    def test_no_test_tuning(self):
        r = row("x", ["a"], {"a": 0.95})
        r["split"] = "challenge"
        with self.assertRaises(ValueError):
            calibrate([r], "local")

    def test_empty_returns(self):
        m = metrics([row("x", ["a"], {})], "local", (0.5, 0))
        self.assertIsNone(m["precision"])
        self.assertEqual(m["recall"], 0)

    def test_no_credit_for_partial_context(self):
        row1 = {"gold": ["a"], "chunks": {"sentence": ["a.0", "b.0", "a.1"]}}
        from backend.app.vee.guide_v1 import Chunk

        parts = [Chunk(k, (k.split(".")[0],), k) for k in row1["chunks"]["sentence"]]
        m = measure_chunks([row1], parts, "sentence")
        self.assertEqual(m["hit1"], 1)
        self.assertEqual(m["full1"], 0)
        self.assertEqual(m["full3"], 1)
