import unittest
from unittest.mock import patch

import numpy as np

from package_cached_train import build
from review_m1 import align, paired_recall, head_hashes


class ReviewTests(unittest.TestCase):
    def test_confirmation_budget_and_split_guard(self):
        with patch("package_cached_train.package") as pack:
            for seed in (None,44,45,46):
                build("M1A","trial",screen=["E04"],confirm_seed=seed)
                entry = pack.call_args.args[2]
                self.assertIn("'--screen'",entry)
                self.assertIn(f"'--epochs','{25 if seed else 5}'",entry)
                self.assertIn(f"'--seed','{seed or 44}'",entry)
            with self.assertRaises(ValueError):
                build("M1A","trial",confirm_seed=44)
            with self.assertRaises(ValueError):
                build("M1A","trial",screen=["E04"],confirm_seed=47)

    def test_head_rounding(self):
        hashes = head_hashes(1280, 44)
        self.assertEqual(hashes, {
            "c510b538bc4020a2310d787145a0217639618ecf95383b286b4c66aa565f200b",
            "cf08f5456acaf46d145b396d5f9afe5910d098b2880057d34b7ee635d60228b7"})
        self.assertTrue(hashes.isdisjoint(head_hashes(1280, 45)))

    def setUp(self):
        self.ref = [dict(clip_id=str(i),group_id=str(i//2),y=i%2,video=["x",0,3])
                    for i in range(24)]
        self.rows = [dict(clip_id=r["clip_id"],group_id=r["group_id"],y_v=r["y"],
                          frames=3,z_v=i) for i,r in enumerate(self.ref)]

    def test_alignment(self):
        self.assertEqual(align(self.ref,self.rows[::-1]).tolist(),list(range(24)))
        for change in [dict(group_id="other"),dict(y_v=1),dict(frames=2),
                       dict(clip_id="2"),dict(z_v=float("nan"))]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                align(self.ref,[self.rows[0] | change]+self.rows[1:])
        with self.assertRaises(ValueError):
            align(self.ref,self.rows[:-1])

    def test_conditional_recall(self):
        a=np.array([r["y"] for r in self.ref],dtype=float)
        b=a.copy()
        b[1:6:2]=-1
        result=paired_recall(self.ref,a,b)
        self.assertEqual(result["valid"],2000)
        self.assertEqual(result["groups"],12)
        self.assertEqual(result["delta"],.25)
        self.assertEqual((result["only_first"],result["only_second"]),(3,0))
        self.assertIsNone(paired_recall(self.ref,a,np.zeros_like(b)))
