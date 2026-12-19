import itertools
import unittest

import numpy as np
import torch
from m1_arch import REGIONS, SOURCE, masked, select_clips, shapley
from review_arch import audit_shap
from train_ap import inputs, network, validator


class ArchitectureTests(unittest.TestCase):
    def test_permutation_definition(self):
        values = np.random.default_rng(44).normal(size=16)
        want = np.zeros(4)
        for order in itertools.permutations(range(4)):
            mask = 0
            for i in order:
                new = mask | (1 << i)
                want[i] += values[new] - values[mask]
                mask = new
        np.testing.assert_allclose(shapley(values), want / 24)
        with self.assertRaises(ValueError):
            shapley([np.nan] * 16)

    def test_masks(self):
        raw = np.zeros((2, 256, 256, 3), np.uint8)
        self.assertTrue(np.all(masked(raw, 0) == 128))
        self.assertTrue(np.all(masked(raw, 15) == raw))
        for i in range(4):
            changed = masked(raw, 1 << i)
            np.testing.assert_array_equal(changed[0], changed[1])
            self.assertEqual(np.mean(changed), 96)
            self.assertEqual(changed[1, i // 2 * 128, i % 2 * 128, 0], 0)
        self.assertFalse(raw.any())

    def test_shap_audit(self):
        rows = [
            {"clip_id": str(i), "group_id": i // 2, "y": i // 20} for i in range(40)
        ]
        chosen = select_clips(rows)
        self.assertEqual(chosen, select_clips(rows[::-1]))
        self.assertEqual(len({r["group_id"] for r in chosen}), 16)
        report = {"config": {"trial": "E-A"}, "checkpoint_sha256": "abc"}
        obj = {
            "checkpoint_sha256": "abc",
            "trial": "E-A",
            "regions": list(REGIONS),
            "background": 128,
            "details": [
                {
                    "clip_id": r["clip_id"],
                    "values": list(range(16)),
                    "phi": [1, 2, 4, 8],
                    "error": 0,
                }
                for r in chosen
            ],
        }
        self.assertEqual(
            audit_shap(obj, report, rows, [15] * 40)["mean_abs"], [1, 2, 4, 8]
        )
        obj["details"][0]["phi"][0] = 0
        with self.assertRaises(ValueError):
            audit_shap(obj, report, rows, [15] * 40)

    @unittest.skipUnless(
        (SOURCE / "vision.py").exists(), "requires pinned Xception source"
    )
    def test_trainable_xception(self):
        torch.set_num_threads(2)
        net, _ = network("X-A", 44)
        raw = np.random.default_rng(44).integers(
            0, 256, (2, 256, 256, 3), dtype=np.uint8
        )
        x = inputs(raw, "X-A", "cpu")[0]
        self.assertEqual(tuple(x.shape), (2, 3, 256, 256))
        net(x).sum().backward()
        self.assertTrue(torch.isfinite(net.base.last_linear.weight.grad).all())
        net.eval()
        with torch.no_grad():
            pred = net.base(x)[0]
            expected = (pred[:, 1] - pred[:, 0]).mean().item()
        score = validator(
            [{"clip_id": "a", "video": ["", 0, 2]}], {"a": raw}, "X-A", "cpu"
        )(net)
        self.assertAlmostEqual(score[0], expected, places=5)
