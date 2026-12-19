import unittest

from package_lr44 import PLAN
from review_ap import ARCH_TRAINER, LR_TRAINER
from review_lr44 import TRIALS, select_rates
from train_ap import configuration


class RateTests(unittest.TestCase):
    def setUp(self):
        self.rows = {
            k: {
                "config": configuration(t, 44, lr),
                "gpu": "T4",
                "torch": "v",
                "torchvision": "tv",
                "source_sha256": {
                    "train_ap": LR_TRAINER if k in PLAN else ARCH_TRAINER
                },
                "head_sha256": k[0],
                "schedule_sha256": "schedule",
                "probe_sha256": "p",
                "data_sha256": "d",
                "eligible": True,
                "best_ap": 0.4,
            }
            for k, (t, lr) in TRIALS.items()
        }

    def test_lr_grid(self):
        self.assertEqual(len(PLAN), 7)
        self.assertEqual(len(set(TRIALS.values())), 11)
        self.assertEqual(configuration("X-A", 44, 0.0001)["lr"], 0.0001)
        for trial, lr in [("X-B", 0.001), ("X-A", 0.1), ("E01", 0.0001)]:
            with self.assertRaises(ValueError):
                configuration(trial, 44, lr)

    def test_joint_selection(self):
        self.rows["eb3"]["best_ap"] = 0.7
        self.rows["ea3"]["best_ap"] = 0.2
        self.rows["eb4"]["best_ap"] = 0.6
        self.assertEqual(select_rates(self.rows), {"E": 0.0001, "R": 0.0001})
        self.rows["ea3"]["best_ap"] = 0.5
        self.rows["rb4"]["eligible"] = False
        self.assertEqual(select_rates(self.rows), {"E": 0.001, "R": None})
        del self.rows["eb4"]
        self.assertIsNone(select_rates(self.rows)["E"])

    def test_wrong_inputs(self):
        for k in (
            "source_sha256",
            "schedule_sha256",
            "head_sha256",
            "torchvision",
            "data_sha256",
        ):
            with self.subTest(k=k):
                row = self.rows["rb4"]
                saved = row[k]
                row[k] = (
                    {"train_ap": "invalid"} if k == "source_sha256" else "different"
                )
                with self.assertRaises(ValueError):
                    select_rates(self.rows)
                row[k] = saved
