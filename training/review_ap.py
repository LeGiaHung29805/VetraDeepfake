"""Recompute single-channel AP, stopping, thresholds and matched comparisons locally."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import numpy as np
import torch

from assets import digest
from early_stopping import VERSION, eligible, replay
from m1a_cache import indexes
from m1a_screen import metrics, sampling_plan
from media import decode, face_samples, sound_samples
from pipeline import dump
from review_m1 import head_hashes, paired_recall
from review_m1a import require, verify_metrics
from train_ap import FEATURES, PAIRS, configuration, identity, inputs, network


# The five seed-44 feature jobs predate the X-A and post-training SHAP branches.
# Restrict compatibility to the exact reviewed pair of trainer revisions.
FEATURE_TRAINER = "47d533c64c15e4c90dcda0c5faab50e31d4e412c16be54ea2aa652244d914c36"
ARCH_TRAINER = "2da639469942e93bc4d8cf1713dab56d518a8c3a565a9e1febbc22b948ae79a0"
LR_TRAINER = "1ef9a39cc2ac4eed5468333a9668b605ddf03a35680c235f58bf2057d3af80db"


def audio_index(cache):
    parts = [json.loads(next(cache.rglob(f"vetra-2fps-{i}.json")).read_bytes())["items"]
             for i in range(3)]
    data = {"train":[],"validation":[]}
    for group in zip(*parts, strict=True):
        for r in group:
            if r["split"] in data and r["mode"] in ("B2","B3"):
                data[r["split"]].append(dict(clip_id=r["clip_id"],group_id=r["group_id"],
                                             video=r["audio"],y=int(r["y_a"])))
    return data


def verify(root, data, probe):
    r = json.loads((root/"report.json").read_bytes())
    require(r.get("protocol")==VERSION and r.get("synthetic") is False, "Not an AP selection run")
    cfg = r["config"]
    trial,seed = cfg["trial"],cfg["seed"]
    expected = configuration(trial,seed,cfg["lr"] if trial in PAIRS + ("X-A",) else None)
    require(cfg==expected, "Unexpected configuration")
    for key,value in identity(data,cfg,False,"cpu").items():
        if key=="source_sha256" and seed==44 and value["train_ap"]==LR_TRAINER:
            prior=r[key].get("train_ap")
            if trial in FEATURES and prior==FEATURE_TRAINER:
                value=dict(value,train_ap=FEATURE_TRAINER)
            # Only the LR argument guard changed for this round.
            if trial in ("E-A","R-A","X-A") and cfg["lr"]==.001 and prior==ARCH_TRAINER:
                value=dict(value,train_ap=ARCH_TRAINER)
        if key not in ("device","gpu","torch"):
            require(value==r[key],"Protocol mismatch: "+key)
    require(r["counts"]=={k:len(v) for k,v in data.items()},"Coverage mismatch")
    for name, key in [("latest.pt","latest_sha256"),("best.pt","checkpoint_sha256"),
                      ("schedule.npy","schedule_sha256")]:
        require(digest(root/name)==r[key],name+" mismatch")
    schedule = np.load(root/"schedule.npy",allow_pickle=False)
    require(np.array_equal(schedule,np.asarray(sampling_plan(data["train"],seed,100),dtype=np.int32)),
            "Training schedule mismatch")
    state = replay(r["history"],cfg["lr"])
    require(state["epoch"]==r["stop_epoch"] and state["reason"]==r["reason"] and
            state["best_epoch"]==r["best_epoch"] and state["best_ap"]==r["best_ap"],
            "Invalid stopping record")
    require(r["lr_reductions"]==[h["epoch"] for h in r["history"] if h["lr"]!=h["next_lr"]],
            "LR changes differ")
    require(r["eligible"]==eligible(r),"Invalid eligibility")
    require(r["reason"]!="interrupted","Resume this run before comparison")
    require(digest(root/"validation.json")==r["validation_sha256"],"Validation digest mismatch")
    rows = json.loads((root/"validation.json").read_bytes())
    ref = data["validation"]
    for a,b in zip(rows,ref,strict=True):
        require((a["clip_id"],a["group_id"],a["y"],a["count"])==
                (b["clip_id"],b["group_id"],b["y"],b["video"][2]),"Validation row mismatch")
    z = np.array([row["logit"] for row in rows])
    require(np.isfinite(z).all(),"Invalid logit")
    values = metrics(np.array([row["y"] for row in ref]),z)
    verify_metrics({"mean":values},{"mean":r["validation"]})
    require(abs(values["ap"]-r["best_ap"])<1e-6,"Best AP mismatch")
    net,head = network(trial,seed,pretrained=False)
    if trial in PAIRS:
        from m1_pair import ARCH
        width = net.classifier[-1].in_features if trial[0]=="E" else net.fc.in_features
        require(r["head_sha256"] in head_hashes(width,seed),"Head initialization mismatch")
        require(r["imagenet_sha256"]==(ARCH[trial[0]][2] if trial.endswith("-B") else None),
                "Pretraining source mismatch")
    net.load_state_dict(torch.load(root/"best.pt",map_location="cpu",weights_only=True))
    frames,wave,_ = decode(probe,2)
    raw = sound_samples(wave)[0] if cfg["model"]=="M2A" else face_samples(frames,2)[0]
    require(len(raw)>0,"No probe samples")
    with torch.inference_mode():
        pred = net.eval()(*inputs(raw,trial,"cpu")).flatten()
    require(len(pred)==len(raw) and torch.isfinite(pred).all(),"Probe failed")
    result = {k:r[k] for k in ("config","reason","stop_epoch","best_epoch","best_ap","seconds",
              "gpu_hours","peak_mib","latency","lr_reductions","eligible","checkpoint_sha256",
              "head_sha256","data_sha256","schedule_sha256","source_sha256","torch","gpu")}
    result.update(validation=values,probe_samples=len(raw),probe_sha256=digest(probe))
    return result,z


def comparable_source(record):
    """After verify(), treat the two X-A CLI guard variants as equivalent for E/R."""
    hashes = record["source_sha256"]
    if (record["config"]["trial"] in PAIRS and
            hashes.get("train_ap") == ARCH_TRAINER):
        return dict(hashes, train_ap=LR_TRAINER)
    return hashes


def shared_rate(results, arch):
    from m1_pair import RATES,choose_lr
    scores = defaultdict(dict)
    heads,schedules = set(),set()
    for r in results:
        c = r["config"]
        if c["seed"]!=44 or c["trial"] not in (arch+"-A",arch+"-B"):
            continue
        require(r["eligible"],"Not eligible for LR selection")
        group = c["trial"][-1]
        require(group not in scores[c["lr"]],"Duplicate trial")
        heads.add(r["head_sha256"])
        schedules.add(r["schedule_sha256"])
        scores[c["lr"]][group]=r["best_ap"]
    if set(scores)==set(RATES) and all(set(pair)=={"A","B"} for pair in scores.values()):
        require(len(heads)==len(schedules)==1,"Unmatched head or schedule")
        return choose_lr(scores)
    return None


def compare(roots,cache,probe):
    data,_ = indexes(cache)
    target = json.loads((roots[0]/"report.json").read_bytes())["config"]["target"]
    if target=="y_a":
        data = audio_index(cache)
    ref = data["validation"]
    results, logits, diffs = {}, {}, {}
    for root in roots:
        record,z = verify(root,data,probe)
        c = record["config"]
        key = f'{c["trial"]}_{c["lr"]}_{c["seed"]}'
        require(key not in results and c["target"]==target,"Duplicate or mixed tasks")
        results[key],logits[key] = record,z
    for key,record in results.items():
        c = record["config"]
        base = ("M2A" if target=="y_a" else "E01")+"_0.001_"+str(c["seed"])
        if c["trial"] in PAIRS or c["trial"]=="X-A":
            base = key.replace("-B_","-A_")
        if key==base or base not in results or not (record["eligible"] and results[base]["eligible"]):
            continue
        require(comparable_source(record)==comparable_source(results[base]),"Unmatched sources")
        for field in ("data_sha256","schedule_sha256","torch","head_sha256"):
            require(record[field]==results[base][field],"Unmatched "+field)
        diffs[key+" minus "+base] = paired_recall(ref,logits[key],logits[base])
    return dict(protocol=VERSION,split="validation",target=target,clips=len(ref),
                results=results,paired=diffs,shared_lr={a:shared_rate(list(results.values()),a)
                for a in ("E","R") if any(r["eligible"] and r["config"]["trial"].startswith(a+"-")
                                           for r in results.values())})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("runs",nargs="+",type=Path)
    parser.add_argument("--cache",type=Path,default=Path("artifacts/cache-verified"))
    parser.add_argument("--probe",type=Path,default=Path("tests/fixtures/example/probe.mp4"))
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    torch.set_num_threads(2)
    report=compare(args.runs,args.cache,args.probe)
    if args.out.exists():
        raise FileExistsError(args.out)
    dump(args.out,report)
    for key,r in report["results"].items():
        print(key,r["reason"],r["best_epoch"],r["stop_epoch"],r["validation"])
    print(report["paired"])
