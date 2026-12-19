"""Train one single-channel candidate using specs/training/early-stopping.md."""
import argparse
from dataclasses import asdict
import hashlib
import io
import json
from pathlib import Path
import random
from time import monotonic

import numpy as np
import torch
from sklearn.metrics import average_precision_score

from assets import digest
from early_stopping import (VERSION, MAX_EPOCHS, Progress, advance, eligible, replay,
                            scheduler, validate_target)
from m1a_cache import MANIFEST, INDEX_HASHES, FPS, fingerprint, indexes, stage_video
from m1a_screen import (WithFeature, evaluate, metrics, prepare, sampling_plan,
                        validation_batches)
from m1_recipes import objective, optimizer, pos_weight, RECIPES
from pipeline import dump
from train import SmallCNN, preprocess

FEATURES = ("E01","E02","E03","E03-W","E04")
PAIRS = ("E-A","E-B","R-A","R-B")
TRIALS = FEATURES + PAIRS + ("X-A","M2A","M2A-balanced") + tuple(RECIPES)


def configuration(trial, seed, lr=None):
    if trial not in TRIALS or seed not in (44,45,46):
        raise ValueError("Unknown trial or seed")
    if lr is not None and (trial not in PAIRS + ("X-A",) or lr not in (.001,.0001)):
        raise ValueError("LR override only allowed for RGB architecture trials")
    opt, rate, loss = RECIPES.get(trial, ("A01",lr or .001,"B02" if trial=="M2A-balanced" else "B01"))
    audio = trial.startswith("M2A")
    return dict(trial=trial,seed=seed,optimizer=opt,lr=rate,loss=loss,batch=2,accumulate=4,
                weight_decay=.01,target="y_a" if audio else "y_v",pooling="mean_logit",
                model="M2A" if audio else "M1B" if trial.endswith("-B") else "M1A")


def load_data(root, stage, audio):
    data, files = indexes(root)
    if not audio:
        return data, stage_video(data,files,stage)
    from cache_reader import restore
    ix, arrays = restore(root,stage,"audio",{"train","validation"})
    data = {"train":[], "validation":[]}
    groups = {}
    for r in ix["items"]:
        split = r["split"]
        if groups.setdefault(r["group_id"],split) != split:
            raise ValueError("Group leakage")
        if r["mode"] in ("B2","B3"):
            # Uniform temporal sampling uses the window count for either channel.
            data[split].append(dict(clip_id=r["clip_id"],group_id=r["group_id"],
                                    video=r["audio"],y=int(r["y_a"])))
    if [len(data[s]) for s in data] != [7981,4134]:
        raise ValueError("Unexpected audio coverage")
    return data, arrays


def network(trial, seed, pretrained=True):
    if trial=="X-A":
        from m1_arch import XceptionScore
        return XceptionScore(seed),None
    torch.manual_seed(seed)
    if trial in PAIRS:
        import m1_pair
        initial = m1_pair.imagenet(trial[0]) if trial.endswith("-B") and pretrained else None
        return m1_pair.model(trial[0],seed,initial)
    if trial in FEATURES[1:]:
        return WithFeature(trial), None
    return SmallCNN(1 if trial.startswith("M2A") else 3), None


def inputs(raw, trial, device):
    if trial=="X-A":
        from media import tensor
        return (tensor(raw,True,device),)
    if trial in PAIRS:
        from m1_pair import batch_images
        return (batch_images(raw,device),)
    if trial.startswith("M2A"):
        return (preprocess(raw,"M2A").to(device),)
    return prepare(raw,trial if trial in FEATURES else "E01",device)


def validator(rows, arrays, trial, device):
    if trial=="X-A":
        from m1_arch import x_validation
        return lambda net: x_validation(net,rows,arrays,device)
    if trial in PAIRS:
        from m1_pair import validate
        return lambda net: validate(net,rows,arrays,device)[0]
    sizes = [r["video"][2] for r in rows]
    if trial.startswith("M2A"):
        batches, pending = [], []
        for r in rows:
            for window in arrays[r["clip_id"]]:
                pending.append(window)
                if len(pending)==64:
                    batches.append(inputs(np.stack(pending),trial,"cpu"))
                    pending.clear()
        if pending:
            batches.append(inputs(np.stack(pending),trial,"cpu"))
    else:
        batches = validation_batches(rows, arrays, trial if trial in FEATURES else "E01", device)
    def predict(net):
        return np.array([z.mean() for z in evaluate(net,batches,sizes,device)])
    return predict


@torch.inference_mode()
def latency(net, rows, arrays, trial, device):
    """Median per-clip latency including preprocessing, excluding media decoding."""
    times = []
    net.eval()
    for row in rows[:104]:
        raw = arrays[row["clip_id"]]
        start = monotonic()
        net(*inputs(raw,trial,device)).mean().item()
        times.append((monotonic()-start)*1000)
    measured = times[4:] or times
    return dict(clips=len(measured),median_ms=float(np.median(measured)))


def train_epoch(net, opt, scaler, rows, arrays, order, config, device, weight):
    net.train()
    total = torch.zeros((),device=device)
    batch = config["batch"]
    step = batch*config["accumulate"]
    for start in range(0,len(order),step):
        items = order[start:start+step]
        raw = np.stack([arrays[rows[j]["clip_id"]][i] for j,i in items])
        x = inputs(raw,config["trial"],device)
        y = torch.tensor([rows[j]["y"] for j,_ in items],dtype=torch.float32,device=device)
        opt.zero_grad(set_to_none=True)
        for k in range(0,len(items),batch):
            with torch.autocast("cuda",enabled=device=="cuda"):
                z = net(*(t[k:k+batch] for t in x)).flatten()
                loss = objective(z,y[k:k+batch],config["loss"],weight)
            total += loss.detach()
            scaler.scale(loss/len(items)).backward()
        scaler.step(opt)
        scaler.update()
    avg = total.item()/len(order)
    if not np.isfinite(avg):
        raise ValueError("Non-finite loss")
    return avg


def pack(obj):
    buf = io.BytesIO()
    torch.save(obj,buf)
    return buf.getvalue()


def atomic(path, payload):
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(payload)
    tmp.replace(path)


def rng_state(cuda):
    algo, keys, pos, gauss, cached = np.random.get_state()
    return dict(python=random.getstate(),numpy=(algo,keys.tolist(),pos,gauss,cached),
                cpu=torch.get_rng_state(),cuda=torch.cuda.get_rng_state() if cuda else None)


def restore_rng(state):
    random.setstate(state["python"])
    algo,keys,pos,gauss,cached = state["numpy"]
    np.random.set_state((algo,np.array(keys,dtype=np.uint32),pos,gauss,cached))
    torch.set_rng_state(state["cpu"])
    if state["cuda"] is not None:
        torch.cuda.set_rng_state(state["cuda"])


def source_hashes():
    names = ("early_stopping","train_ap","m1a_screen","m1a_cache","m1_pair","m1_recipes",
             "train","cache_parts","cache_reader","media","evaluate","assets","pipeline","fusion")
    return {n:hashlib.sha256(Path(__file__).with_name(n+".py").read_text(encoding="utf8").encode()).hexdigest()
            for n in names}


def identity(data, config, synthetic, device):
    row_hash = hashlib.sha256(json.dumps(data,separators=(",",":")).encode()).hexdigest()
    sources=source_hashes()
    if config["trial"] in PAIRS or config["trial"]=="X-A":
        from assets import ASSETS
        sources["m1_arch"]=hashlib.sha256(Path(__file__).with_name("m1_arch.py").read_text(encoding="utf8").encode()).hexdigest()
        if config["trial"]=="X-A":
            sources["vision"]=ASSETS["vision.py"][1]
    return dict(protocol=VERSION, config=config, synthetic=synthetic, manifest_sha256=MANIFEST,
                index_sha256=list(INDEX_HASHES), fps=FPS, pipeline_id="scratch-"+fingerprint(FPS),
                data_sha256=row_hash,source_sha256=sources,torch=str(torch.__version__),
                device=device, gpu=torch.cuda.get_device_name() if device=="cuda" else None)


def run(data, arrays, config, out, device, resume=None, seconds=None, synthetic=False, setup=0.):
    tick = monotonic()
    out.mkdir(parents=True,exist_ok=False)
    train,val = data["train"],data["validation"]
    for split in (train,val):
        validate_target([r["y"] for r in split])
    labels = np.array([r["y"] for r in val])
    seed, trial = config["seed"],config["trial"]
    random.seed(seed)
    np.random.seed(seed)
    cuda = device=="cuda"
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    meta = identity(data,config,synthetic,device)
    net,head = network(trial,seed,pretrained=resume is None)
    meta["head_sha256"] = head
    if trial in PAIRS:
        from m1_pair import ARCH, torchvision
        meta.update(torchvision=str(torchvision.__version__),
                    imagenet_sha256=ARCH[trial[0]][2] if trial.endswith("-B") else None)
    net.to(device)
    opt = optimizer(net,config["optimizer"],config["lr"])
    sched = scheduler(opt)
    scaler = torch.amp.GradScaler("cuda",enabled=cuda)
    weight = torch.tensor(pos_weight(train),device=device)
    # Compact, deterministic full schedule. Only one (clip, frame) per train clip per epoch.
    plan = np.asarray(sampling_plan(train,seed,MAX_EPOCHS),dtype=np.int32)
    np.save(out/"schedule.npy",plan,allow_pickle=False)
    meta["schedule_sha256"] = digest(out/"schedule.npy")
    meta["counts"] = {k:len(v) for k,v in data.items()}
    meta["positive_weight"] = float(weight.item()) if config["loss"]=="B02" else 1.
    state, history, elapsed, best = Progress(), [], 0., None
    print("PREPARE",trial,meta["counts"],flush=True)
    predict = validator(val,arrays,trial,device)
    if resume:
        prior = json.loads((resume/"report.json").read_bytes())
        if prior["reason"]!="interrupted" or digest(resume/"latest.pt")!=prior["latest_sha256"]:
            raise ValueError("Missing or damaged interrupted state")
        if digest(resume/"schedule.npy")!=meta["schedule_sha256"]:
            raise ValueError("Schedule changed")
        snap = torch.load(resume/"latest.pt",map_location="cpu",weights_only=True)
        if (snap["meta"]!=meta or snap["state"]!=replay(snap["history"],config["lr"])
                or snap["history"]!=prior["history"] or snap["best_sha256"]!=prior["checkpoint_sha256"]):
            raise ValueError("Resume protocol mismatch")
        state = Progress(**snap["state"])
        if state.reason != "interrupted":
            raise ValueError("Trial already completed")
        history,elapsed,best = snap["history"],snap["seconds"],snap["best"]
        if hashlib.sha256(best).hexdigest()!=snap["best_sha256"]:
            raise ValueError("Corrupted best checkpoint")
        net.load_state_dict(snap["network"])
        opt.load_state_dict(snap["optimizer"])
        sched.load_state_dict(snap["scheduler"])
        scaler.load_state_dict(snap["amp"])
        restore_rng(snap["rng"])
        del snap
    prep_seconds = monotonic()-tick + setup
    def report(reason):
        runtime = elapsed + setup + monotonic()-tick
        return dict(meta,history=history,best_epoch=state.best_epoch,best_ap=state.best_ap,
                    stop_epoch=state.epoch,reason=reason,seconds=runtime,setup_seconds=setup,
                    preparation_seconds=prep_seconds,parameters=sum(p.numel() for p in net.parameters()),
                    gpu_hours=runtime/3600 if cuda else 0.,peak_mib=torch.cuda.max_memory_allocated()/2**20 if cuda else None,
                    lr_reductions=[r["epoch"] for r in history if r["lr"]!=r["next_lr"]],
                    checkpoint_sha256=hashlib.sha256(best).hexdigest(), eligible=False,
                    latest_sha256=digest(out/"latest.pt"))
    while state.reason=="interrupted":
        start = monotonic()
        loss = train_epoch(net,opt,scaler,train,arrays,plan[state.epoch],config,device,weight)
        val_time = monotonic()
        scores = predict(net)
        ap = float(average_precision_score(labels,scores))
        improved,row = advance(state,sched,ap)
        if improved:
            best = pack(net.state_dict())
        row.update(loss=loss,seconds=monotonic()-start,validation_seconds=monotonic()-val_time)
        history.append(row)
        print("EPOCH",trial,row,flush=True)
        snap = dict(meta=meta,history=history,state=asdict(state),best=best,
                    best_sha256=hashlib.sha256(best).hexdigest(),network=net.state_dict(),
                    optimizer=opt.state_dict(),scheduler=sched.state_dict(),amp=scaler.state_dict(),
                    rng=rng_state(cuda),seconds=elapsed+setup+monotonic()-tick)
        atomic(out/"latest.pt",pack(snap))
        del snap
        atomic(out/"best.pt",best)
        if state.reason=="interrupted":
            pending = report("interrupted")
            dump(out/"report.json",pending)
            if seconds is not None and monotonic()-tick+setup+max(r["seconds"] for r in history)>=seconds:
                print("INTERRUPTED",trial,state.epoch,flush=True)
                return pending
    final = report(state.reason)
    if digest(out/"best.pt")!=final["checkpoint_sha256"]:
        raise ValueError("Best checkpoint mismatch")
    net.load_state_dict(torch.load(out/"best.pt",map_location=device,weights_only=True))
    z = predict(net)
    values = metrics(labels,z)
    if abs(values["ap"]-state.best_ap)>1e-6:
        raise ValueError("Validation AP mismatch after reload")
    dump(out/"validation.json",[dict(clip_id=r["clip_id"],group_id=r["group_id"],y=r["y"],
                                    count=r["video"][2],logit=float(v)) for r,v in zip(val,z,strict=True)])
    timings = latency(net,val,arrays,trial,device)
    final = report(state.reason)
    final.update(validation=values,validation_sha256=digest(out/"validation.json"),latency=timings)
    final["eligible"] = eligible(final)
    dump(out/"report.json",final)
    if not synthetic and (trial in PAIRS or trial=="X-A"):
        from m1_arch import explain
        explain(net,val,arrays,trial,device,out,final)
    print("FINISHED",trial,state.reason,state.epoch,state.best_epoch,values,flush=True)
    return final


def main(root, stage, out, trial, seed=44, lr=None, device="cuda", resume=None, seconds=None):
    start = monotonic()
    config=configuration(trial,seed,lr)
    torch.set_num_threads(2)
    print("START",VERSION,config,flush=True)
    data,arrays=load_data(root,stage,config["model"]=="M2A")
    setup=monotonic()-start
    print("STAGED",setup,flush=True)
    return run(data,arrays,config,out,device,resume,seconds,setup=setup)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--stage",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--trial",choices=TRIALS,required=True)
    p.add_argument("--seed",type=int,default=44)
    p.add_argument("--lr",type=float)
    p.add_argument("--device",choices=["cpu","cuda"],default="cpu")
    p.add_argument("--resume",type=Path)
    p.add_argument("--seconds",type=int)
    main(**vars(p.parse_args()))
