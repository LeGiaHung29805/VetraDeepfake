import unittest

import numpy as np
import torch
from m1_frequency import TRIALS, ranking
from m1a_screen import feature_map
from scipy.fft import dctn
from train_ap import configuration


class FrequencyTests(unittest.TestCase):
    def test_fft_dct_and_haar_against_reference(self):
        # Independent CPU implementation on a non-symmetric crop.
        img = np.random.default_rng(44).integers(0, 256, (256, 256, 3), dtype=np.uint8)
        gray = img @ np.array([0.299, 0.587, 0.114]) / 255
        spectrum = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(gray, norm="ortho"))))
        blocks = gray.reshape(32, 8, 32, 8).transpose(0, 2, 1, 3)
        coeff = dctn(blocks, axes=(-2, -1), norm="ortho")
        a, b = gray[::2, ::2], gray[::2, 1::2]
        c, d = gray[1::2, ::2], gray[1::2, 1::2]
        haar = np.abs(np.stack([a - b + c - d, a + b - c - d, a - b - c + d])) / 2
        expected = {
            "E02": spectrum.reshape(1, 32, 8, 32, 8).mean((2, 4)),
            "E03": np.abs(coeff.transpose(2, 3, 0, 1).reshape(64, 32, 32)),
            "E03-W": haar.reshape(3, 32, 4, 32, 4).mean((2, 4)),
        }
        for trial, value in expected.items():
            with self.subTest(trial=trial):
                got = feature_map(torch.from_numpy(img[None]), trial)[0].numpy()
                np.testing.assert_allclose(got, value, rtol=1e-5, atol=4e-6)

    def setUp(self):
        self.rows = {
            trial: {
                "config": configuration(trial, 44),
                "source_sha256": "code",
                "data_sha256": "data",
                "schedule_sha256": "schedule",
                "torch": "v",
                "gpu": "T4",
                "probe_sha256": "probe",
                "head_sha256": None,
                "eligible": True,
                "reason": "early_stop",
                "latency": {"clips": 100, "median_ms": 20},
                "peak_mib": 800,
                "validation": {"ap": 0.5, "alerts": {"fpr": 0.02, "recall": 0.1}},
            }
            for trial in TRIALS
        }

    def test_ordering(self):
        self.rows["E04"]["validation"]["alerts"]["recall"] = 0.11
        self.rows["E03-W"]["validation"]["ap"] = 0.6
        self.rows["E03"]["latency"]["median_ms"] = 19
        self.rows["E02"]["peak_mib"] = 700
        self.assertEqual(ranking(self.rows)[0], ["E04", "E03-W", "E03", "E02", "E01"])

    def test_exclusions_and_mismatch(self):
        self.rows["E01"]["validation"]["alerts"] = None
        self.rows["E02"]["validation"]["alerts"]["fpr"] = 0.021
        self.rows["E03"]["reason"] = "max_epochs"
        self.rows["E03-W"]["eligible"] = False
        self.assertEqual(ranking(self.rows)[0], ["E04"])
        self.rows["E02"]["schedule_sha256"] = "changed"
        with self.assertRaises(ValueError):
            ranking(self.rows)
        del self.rows["E02"]
        with self.assertRaises(ValueError):
            ranking(self.rows)
