import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import torch

from early_stopping import Progress, advance, scheduler, replay, validate_target, eligible
from train_ap import configuration, run
from review_ap import shared_rate, verify


class StopTests(unittest.TestCase):
    def trace(self, values):
        state = Progress()
        sched = scheduler(torch.optim.SGD([torch.zeros(())],lr=.001))
        rows = []
        for x in values:
            _,r = advance(state,sched,x)
            rows.append(r)
        self.assertEqual(replay(rows,.001),vars(state))
        return state,rows

    def test_flat(self):
        s,r = self.trace([.4]*15)
        self.assertEqual((s.reason,s.best_epoch,s.stale),("early_stop",1,14))
        self.assertEqual([x["epoch"] for x in r if x["lr"]!=x["next_lr"]],[6,11])
        self.assertEqual(r[6]["lr"],.0005)
        with self.assertRaises(RuntimeError):
            s.update(.8)

    def test_delta_and_scheduler(self):
        s,r=self.trace([.5,.5003,.5007,.501,.501,.501])
        self.assertEqual((s.best_epoch,s.stale,s.anchor),(4,2,.501))
        self.assertEqual(r[-1]["next_lr"],.0005)
        s,r=self.trace([.5]*6+[.502]+[.502]*10)
        self.assertEqual((s.epoch,s.stale,s.best_epoch),(17,10,7))
        s,r=self.trace([.74+.001*i for i in range(16)]+[.756]+[.756]*5+[.7566]*5)
        self.assertEqual((s.epoch,s.best_epoch,s.reason),(27,23,"early_stop"))

    def test_cap_bad_data_and_pilots(self):
        s,_=self.trace([i/100 for i in range(100)])
        self.assertEqual((s.reason,s.best_epoch),("max_epochs",100))
        for ap in (None,float("nan"),float("inf"),-.1,1.1):
            with self.assertRaises(ValueError):
                Progress().update(ap)
        with self.assertRaises(ValueError):
            validate_target([1,1])
        for r in ({"epochs":5},{"reason":"interrupted"},{"reason":"max_epochs"}):
            self.assertFalse(eligible(r))

    def test_matched_rates(self):
        trials = [dict(config=configuration("E-"+g,44,lr),eligible=True,best_ap=.4,
                       head_sha256="same",schedule_sha256="same")
                  for g in ("A","B") for lr in (.001,.0001)]
        self.assertIsNone(shared_rate(trials[:-1],"E"))
        self.assertEqual(shared_rate(trials,"E"),.0001)
        trials[1]["eligible"]=False
        with self.assertRaises(ValueError):
            shared_rate(trials,"E")

    def test_review_on_fixture(self):
        torch.set_num_threads(2)
        rows=[dict(clip_id=str(i),group_id=str(i),y=i%2,video=["chunk",0,2]) for i in range(6)]
        data={"train":rows[:4],"validation":rows[4:]}
        rng=np.random.default_rng(9)
        arrays={r["clip_id"]:rng.integers(256,size=(2,256,256,3),dtype=np.uint8) for r in rows}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"fixture"
            report=run(data,arrays,configuration("E04",44),path,"cpu",synthetic=True)
            probe=Path(__file__).resolve().parents[1]/"tests/fixtures/example/probe.mp4"
            with self.assertRaisesRegex(ValueError,"selection run"):
                verify(path,data,probe)
            # Exercise the remainder of the verifier in an isolated temporary fixture only.
            report.update(synthetic=False,eligible=True)
            (path/"report.json").write_text(json.dumps(report))
            summary,z=verify(path,data,probe)
            self.assertEqual(len(z),2)
            self.assertTrue(summary["probe_samples"]>0)
            report["history"][3]["lr"]=.2
            (path/"report.json").write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError,"history"):
                verify(path,data,probe)

    def test_reload_and_resume(self):
        torch.set_num_threads(2)
        rows=[dict(clip_id=str(i),group_id=str(i),y=i%2,video=["chunk",0,2]) for i in range(6)]
        data={"train":rows[:4],"validation":rows[4:]}
        rng=np.random.default_rng(1)
        arrays={r["clip_id"]:rng.integers(256,size=(2,256,256,3),dtype=np.uint8) for r in rows}
        config=configuration("E01",44)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            def trial(tag,resume=None,seconds=None):
                return run(data,arrays,config,path/tag,"cpu",resume,seconds,synthetic=True)
            full=trial("full")
            part=trial("part",seconds=0)
            self.assertEqual(part["reason"],"interrupted")
            self.assertFalse(eligible(part))
            done=trial("resumed",path/"part")
            self.assertEqual(done["stop_epoch"],full["stop_epoch"])
            self.assertEqual(done["validation_sha256"],full["validation_sha256"])
            self.assertEqual([r["loss"] for r in full["history"]],[r["loss"] for r in done["history"]])
            self.assertFalse(eligible(done))
            self.assertTrue(eligible(dict(done,synthetic=False)))
            (path/"part/latest.pt").write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError,"damaged"):
                trial("bad",path/"part")

    def test_audio_and_extra(self):
        torch.set_num_threads(2)
        rows=[dict(clip_id=str(i),group_id=str(i),y=i%2,video=["chunk",0,2]) for i in range(6)]
        data={"train":rows[:4],"validation":rows[4:]}
        rng=np.random.default_rng(2)
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("M2A","E04","B02"):
                arrays={r["clip_id"]:(rng.normal(size=(2,64600)).astype("float32") if name=="M2A"
                        else rng.integers(256,size=(2,256,256,3),dtype=np.uint8)) for r in rows}
                result=run(data,arrays,configuration(name,44),Path(tmp)/name,"cpu",seconds=0,synthetic=True)
                self.assertEqual(result["stop_epoch"],1)
