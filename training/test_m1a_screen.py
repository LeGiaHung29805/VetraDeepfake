import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import zlib

import numpy as np
import torch

from m1a_cache import select, stage_video, STRIDE
from m1a_screen import feature_map, metrics, pooled, sampling_plan, trial
from media import fingerprint
from predict import predict
from train import train


class Forbidden(dict):
    def __getitem__(self, key):
        if key != "split":
            raise AssertionError(f"Held-out field read: {key}")
        return super().__getitem__(key)


class ScreenTest(unittest.TestCase):
    def test_predict_hash_rejected_before_loading(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            report = dict(schema="eng03.train.4.4", model="M1A", pipeline_id=fingerprint(2),
                          checkpoint_sha256=hashlib.sha256(b"original").hexdigest())
            (folder / "train_report.json").write_text(json.dumps(report))
            (folder / "best.pt").write_bytes(b"changed")
            with patch("predict.decode", return_value=([], [], [])), patch("predict.torch.load") as load:
                with self.assertRaisesRegex(ValueError, "Checkpoint mismatch"):
                    predict(folder / "unused.mp4", folder, 2, "cpu")
                load.assert_not_called()

    def test_screen_dispatch_does_not_fall_through(self):
        with patch("m1a_screen.screen", return_value="screened") as handler:
            args = SimpleNamespace(screen=["E01"])
            self.assertEqual(train(args), "screened")
            handler.assert_called_once_with(args)
        with self.assertRaisesRegex(ValueError, "Screening needs M1A"):
            train(SimpleNamespace(screen=["E01"], model="M2A"))

    def test_split_boundary_and_training(self):
        torch.set_num_threads(2)
        rng = np.random.default_rng(44)
        raw = rng.integers(0, 256, (12, 256, 256, 3), dtype=np.uint8).tobytes()
        rows = [dict(split=s, mode="B3", y_v=i % 2, clip_id=str(i), group_id=str(i),
                     video=["rgb", 2*i*STRIDE, 2])
                for i, s in enumerate(["train", "train", "test", "validation", "validation", "calibration"])]
        rows[2] = Forbidden(split="test")
        rows[5] = Forbidden(split="calibration")
        data = select(rows)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            block = root / "rgb.z"
            block.write_bytes(zlib.compress(raw))
            files = {"rgb": (block, len(raw), hashlib.sha256(raw).hexdigest())}
            arrays = stage_video(data, files, root)
            self.assertEqual(set(arrays), {"0", "1", "3", "4"})
            self.assertEqual((root / "m1a.rgb").read_bytes(), raw[:4*STRIDE]+raw[6*STRIDE:10*STRIDE])
            args = SimpleNamespace(device="cpu", out=root, seed=44, batch=2, accumulate=4, patience=5)
            plan = sampling_plan(data["train"], 44, 2)
            self.assertEqual(plan, sampling_plan(data["train"], 44, 2))
            for name in ("E01", "E02", "E03", "E03-W", "E04"):
                result = trial(args, name, data, arrays, plan, {"synthetic": True})
                self.assertEqual(len(result["history"]), 2)
                self.assertEqual(set(result["validation"]), {"P01", "P02", "P03"})
            del arrays
            block.write_bytes(zlib.compress(b"changed"))
            with self.assertRaisesRegex(ValueError, "Damaged chunk"):
                stage_video(data, files, root / "invalid")
        rows[3]["group_id"] = rows[0]["group_id"]
        with self.assertRaises(ValueError):
            select(rows)

    def test_transforms(self):
        x = torch.full((2, 256, 256, 3), 127, dtype=torch.uint8)
        x[1, ::2] = 0
        for key, channels in [("E02", 1), ("E03", 64), ("E03-W", 3), ("E04", 1)]:
            z = feature_map(x, key)
            self.assertEqual(tuple(z.shape), (2, channels, 32, 32))
            self.assertTrue(torch.isfinite(z).all())
            if key in ("E03-W", "E04"):
                self.assertLess(z[0].abs().max().item(), 1e-5)
            if key != "E04":
                self.assertFalse(torch.equal(z[0], z[1]))
        x[1, 128, 128] = 255
        self.assertGreater(feature_map(x, "E04")[1].max().item(), 0)

    def test_threshold_and_pooling(self):
        y = np.array([1] + [0]*2622)
        for fp in (52, 53):
            z = np.zeros_like(y)
            z[:fp+1] = 1
            result = metrics(y, z)
            if fp == 52:
                self.assertEqual(result["alerts"]["fp"], 52)
            else:
                self.assertIsNone(result["alerts"])
        p = pooled([np.array([2.]), np.arange(6.)])
        np.testing.assert_array_equal(p["P03"], [2., 4.5])


if __name__ == "__main__":
    unittest.main()
