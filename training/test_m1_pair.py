import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

from package_m1_pair import build


class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import m1_pair
        except ModuleNotFoundError as exc:
            if exc.name == "torchvision":
                raise unittest.SkipTest("Install torchvision for M1 pairs") from exc
            raise
        cls.pair = m1_pair

    def test_fixed_head_and_strict_backbone(self):
        for arch in ("E","R"):
            make = self.pair.ARCH[arch][0]
            other = make(weights=None).state_dict()
            a, ah = self.pair.model(arch, 44)
            b, bh = self.pair.model(arch, 44, other)
            self.assertEqual(ah, bh)
            self.assertTrue(all(p.requires_grad for p in b.parameters()))
            self.assertFalse(torch.equal(next(a.parameters()),next(b.parameters())))
            other.pop(next(iter(other)))
            with self.assertRaises(RuntimeError):
                self.pair.model(arch, 44, other)

    def test_bad_imagenet_hash(self):
        with tempfile.TemporaryDirectory() as tmp, patch("torch.hub.get_dir",return_value=tmp):
            path=Path(tmp)/"checkpoints"/self.pair.ARCH["E"][1].url.split("/")[-1]
            path.parent.mkdir()
            path.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError,"mismatch"):
                self.pair.imagenet("E")

    def test_paired_rate(self):
        choose = self.pair.choose_lr
        self.assertEqual(choose({.001:dict(A=.4,B=.6),.0001:dict(A=.5,B=.5)}),.0001)
        with self.assertRaises(ValueError):
            choose({.001:dict(A=.4,B=.6)})
        with self.assertRaises(ValueError):
            build("invalid",phase="confirm")

    def test_replay_and_order(self):
        pair=self.pair
        rng=np.random.default_rng(2)
        rows=[dict(clip_id=str(i),group_id=str(i),y=i%2,video=["chunk",i,2]) for i in range(6)]
        self.assertNotEqual(pair.sample_key(rows),pair.sample_key(rows[::-1]))
        arrays={r["clip_id"]:rng.integers(256,size=(2,256,256,3),dtype=np.uint8) for r in rows}
        x=arrays["0"]
        torch.testing.assert_close(pair.batch_images(x,"cpu"),pair.preprocess(x,"M1B"))
        data=dict(train=rows[:4],validation=rows[4:])
        with tempfile.TemporaryDirectory() as tmp:
            net,_=pair.model("E",44)
            schedule=pair.sampling_plan(data["train"],44,1)
            report=pair.fit(net,data,arrays,schedule,.001,Path(tmp)/"trial","cpu")
            self.assertEqual(report["best"]["val_ap"],report["validation"]["ap"])
            arrays["5"]=arrays["5"][:1]
            with self.assertRaisesRegex(ValueError,"frame count"):
                pair.validate(net,rows[4:],arrays,"cpu")
