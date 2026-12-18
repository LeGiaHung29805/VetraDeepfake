"""SmallCNN optimizer and loss screening with a single shared validation cache."""
from pathlib import Path
from time import monotonic
import math

import numpy as np
import torch
from torch.nn import functional as F

from assets import digest
from m1a_cache import INDEX_HASHES, MANIFEST, FPS, fingerprint, indexes, stage_video
from m1a_screen import evaluate, metrics, pooled, prepare, sampling_plan, validation_batches
from pipeline import dump
from train import SmallCNN

OPTIMIZERS = {"A01": torch.optim.AdamW, "A02": torch.optim.Adam,
              "A03": torch.optim.SGD, "A04": torch.optim.RMSprop, "A05": torch.optim.RAdam}
# A01 at 0.001 with B01 is exactly the E01 control.
RECIPES = {f"{key}-{lr}": (key, lr, "B01") for key in OPTIMIZERS
           for lr in ((.01,.03) if key == "A03" else (.0003,.001))}
RECIPES.update({f"B0{i}": ("A01",.001,f"B0{i}") for i in range(2,6)})


def pos_weight(train):
    pos = sum(r["y"] for r in train)
    if not 0 < pos < len(train):
        raise ValueError("Both training classes required")
    return (len(train)-pos)/pos


def objective(z, y, kind, weight):
    z = z.float()
    if kind == "B01":
        return F.binary_cross_entropy_with_logits(z, y, reduction="sum")
    if kind == "B02":
        return F.binary_cross_entropy_with_logits(z,y,pos_weight=weight,reduction="sum")
    if kind in ("B03","B04"):
        # Per-class focusing power; no probability clipping or additional class weights.
        gamma = 2 if kind=="B03" else 4*(1-y)
        ce = F.binary_cross_entropy_with_logits(z, y, reduction="none")
        return ((-torch.expm1(-ce)).pow(gamma)*ce).sum()
    if kind == "B05":
        return F.binary_cross_entropy_with_logits(z, .95*y+.025, reduction="sum")
    raise ValueError("Unsupported loss")


def optimizer(net, name, lr):
    opts = {"momentum": .9} if name=="A03" else {}
    return OPTIMIZERS[name](net.parameters(),lr=lr,weight_decay=.01,**opts)


def fit(key, train, val, arrays, batches, plan, folder, meta, device):
    name, lr, kind = RECIPES[key]
    start = monotonic()
    folder.mkdir()
    path = folder/"best.pt"
    amp = device == "cuda"
    if amp:
        torch.cuda.reset_peak_memory_stats()
    torch.manual_seed(44)
    net = SmallCNN(3).to(device)
    opt = optimizer(net,name,lr)
    weight = torch.tensor(pos_weight(train), device=device)
    scaler = torch.amp.GradScaler("cuda",enabled=amp)
    labels = np.array([r["y"] for r in val])
    sizes = [r["video"][2] for r in val]
    best = None
    history = []
    for epoch, order in enumerate(plan,1):
        tick = monotonic()
        net.train()
        total = torch.zeros((),device=device)
        for i in range(0,len(order),8):
            items = order[i:i+8]
            raw = np.stack([arrays[train[j]["clip_id"]][f] for j,f in items])
            x, = prepare(raw,"E01",device)
            y = torch.tensor([train[j]["y"] for j,_ in items], device=device,dtype=torch.float32)
            opt.zero_grad(set_to_none=True)
            for k in range(0,len(items),2):
                with torch.autocast("cuda",enabled=amp):
                    z = net(x[k:k+2]).flatten()
                    loss = objective(z,y[k:k+2],kind,weight)
                scaler.scale(loss/len(items)).backward()
                total += loss.detach()
            scaler.step(opt)
            scaler.update()
        avg = total.item()/len(order)
        if not math.isfinite(avg):
            raise FloatingPointError(key)
        val_start = monotonic()
        scores = evaluate(net,batches,sizes,device)
        ap = metrics(labels,pooled(scores)["P01"])["ap"]
        row = dict(epoch=epoch,loss=avg,val_ap=ap,seconds=monotonic()-tick,
                   validation_seconds=monotonic()-val_start)
        print(key,row,flush=True)
        history.append(row)
        if best is None or ap > best["val_ap"]:
            best = row
            torch.save(net.state_dict(),path)
    net.load_state_dict(torch.load(path,map_location=device,weights_only=True))
    frames = evaluate(net,batches,sizes,device)
    values = {p:metrics(labels,z) for p,z in pooled(frames).items()}
    if abs(best["val_ap"]-values["P01"]["ap"]) > 1e-6:
        raise ValueError("Recipe reload failed")
    scores_file = folder/"validation.json"
    dump(scores_file,[dict(clip_id=r["clip_id"],group_id=r["group_id"],y_v=r["y"],logits=z.tolist())
                      for r,z in zip(val,frames,strict=True)])
    report = dict(meta,recipe=key,optimizer=name,lr=lr,loss=kind,history=history,best=best,
                  positive_weight=float(weight.item()) if kind=="B02" else 1.,
                  validation=values,checkpoint_sha256=digest(path),validation_sha256=digest(scores_file),
                  seconds=monotonic()-start,peak_mib=torch.cuda.max_memory_allocated()/2**20 if amp else None)
    dump(folder/"train_report.json",report)
    print("RECIPE_VALIDATION",key,values["P01"],flush=True)
    return report


def validate_keys(keys):
    if not keys or len(set(keys))!=len(keys) or not set(keys)<=set(RECIPES):
        raise ValueError("Use a non-empty list of distinct recipe IDs")


def run(root, stage, out, keys):
    validate_keys(keys)
    torch.set_num_threads(2)
    tick = monotonic()
    out.mkdir(parents=True,exist_ok=False)
    data,files = indexes(root)
    train,val = data["train"],data["validation"]
    plan = sampling_plan(train,44,5)
    sampling = out/"sampling.json"
    dump(sampling,dict(ids=[r["clip_id"] for r in train],epochs=plan))
    if digest(sampling)!="d27044b1e8059c7b6b407727790febb5e9d7d4f287ff0ed954d54402f18b2f22":
        raise ValueError("Sampling no longer matches the E01 control")
    code = {n:digest(Path(__file__).with_name(n+".py")) for n in
            ("train","m1a_screen","m1a_cache","evaluate","media","m1_recipes")}
    arrays = stage_video(data,files,stage)
    staged = monotonic()-tick
    batches = validation_batches(val,arrays,"E01","cuda")
    meta = dict(schema="vetra.m1.recipes.1",model="M1A",target="y_v",feature="E01",synthetic=False,
                seed=44,epochs=5,weight_decay=.01,batch=2,accumulate=4,fps=FPS,device="cuda",
                gpu=torch.cuda.get_device_name(),torch_version=str(torch.__version__),
                pipeline_id="scratch-"+fingerprint(FPS),manifest_sha256=MANIFEST,
                index_sha256=INDEX_HASHES,source_sha256=code,sampling_sha256=digest(sampling),
                counts={k:len(v) for k,v in data.items()},cache_seconds=staged,
                validation_prep_seconds=monotonic()-tick-staged)
    for key in keys:
        fit(key,train,val,arrays,batches,plan,out/key,meta,"cuda")
    print("RECIPES_COMPLETE",keys,monotonic()-tick,flush=True)


if __name__=="__main__":
    import argparse
    import re
    from package_cache import ROOT, USER, package
    parser = argparse.ArgumentParser(description="Package a private job without submitting it")
    parser.add_argument("tag")
    parser.add_argument("keys",nargs="+",choices=list(RECIPES))
    args = parser.parse_args()
    validate_keys(args.keys)
    slug = "vetra-m1-"+args.tag
    if not re.fullmatch("[a-z0-9-]{1,32}",args.tag) or (ROOT.parent/"artifacts"/slug).exists():
        parser.error("Choose a fresh tag")
    entry = f"""from m1_recipes import run
run(Path('/kaggle/input'),src/'stage',Path('/kaggle/working/recipes'),{args.keys!r})
"""
    print(package(slug,"assets cache_parts evaluate fusion lavdf_dev media pipeline train "
                  "m1a_cache m1a_screen m1_recipes",entry,
                  [f"{USER}/vetra-cache-2fps-{i}" for i in range(3)]))
