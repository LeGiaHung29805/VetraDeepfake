from pathlib import Path
import tempfile
import unittest

import numpy as np
import torch

from m1_recipes import RECIPES, fit, objective, pos_weight, validate_keys
from m1a_screen import sampling_plan, validation_batches


class RecipeTests(unittest.TestCase):
    def test_losses_and_weights(self):
        self.assertAlmostEqual(pos_weight([{"y":0}]*4944+[{"y":1}]*2453),4944/2453)
        with self.assertRaises(ValueError):
            pos_weight([{"y":1}])
        with self.assertRaises(ValueError):
            validate_keys(["B02","B02"])
        weight=torch.tensor(3.)
        labels=torch.tensor([0.,1.])
        for i, factor in enumerate((2.,4.,.5,1.0625,2.),1):
            logits=torch.zeros(2,requires_grad=True)
            self.assertAlmostEqual(float(objective(logits,labels,f"B0{i}",weight).item()),
                                   np.log(2)*factor,places=5)
            for sign in (-1,1):
                z=torch.tensor([-100.,100.],requires_grad=True)
                loss=objective(z*sign,labels,f"B0{i}",weight)
                loss.backward()
                self.assertTrue(torch.isfinite(loss) and torch.isfinite(z.grad).all())

    def test_all_recipes_cpu(self):
        rng=np.random.default_rng(42)
        rows=[dict(clip_id=str(i),group_id=str(i),y=i%2,video=["x",0,2]) for i in range(6)]
        arrays={r["clip_id"]:rng.integers(256,size=(2,256,256,3),dtype=np.uint8) for r in rows}
        train,val=rows[:4],rows[4:]
        batches=validation_batches(val,arrays,"E01","cpu")
        schedule=sampling_plan(train,44,1)
        with tempfile.TemporaryDirectory() as tmp:
            for key in RECIPES:
                with self.subTest(key=key):
                    report=fit(key,train,val,arrays,batches,schedule,Path(tmp)/key,
                               {"synthetic":True},"cpu")
                    self.assertEqual(report["best"]["val_ap"],report["validation"]["P01"]["ap"])
