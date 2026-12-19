"""ENG03 v4.4. Run from training/. See README.md for scope and data requirements."""
from pathlib import Path
import argparse, csv, re, json, os
import numpy as np
import torch, cv2
from media import Runner, fingerprint, digest, decode, face_samples, sound_samples
import fusion

def dump(path,obj):
    tmp=path.with_suffix(".pending")
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf8")
    tmp.replace(path)

def manifest(csvpath):
    groups,ids,hashes,items={},set(),set(),[]
    root=csvpath.parent.resolve()
    with csvpath.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!="clip_id path group_id split y_v y_a".split():raise ValueError("Check manifest header")
        for i,r in enumerate(reader,2):
            cid,g,s=r["clip_id"],r["group_id"],r["split"]
            if not re.fullmatch("[a-zA-Z0-9_-]{1,70}",cid) or cid.lower() in ids:raise ValueError(f"Invalid or duplicate ID line {i}")
            if not re.fullmatch("[a-zA-Z0-9_-]{1,100}",g) or s not in fusion.PARTS or groups.setdefault(g.lower(),s)!=s:raise ValueError(f"Check groups/split line {i}")
            if any(r[k] not in ("0","1") for k in ("y_v","y_a")):raise ValueError(f"Missing channel label line {i}")
            p=(root/r["path"]).resolve()
            if not p.is_relative_to(root) or not p.is_file() or p.stat().st_size>30*1024**2:raise ValueError(f"Missing, large or external path line {i}")
            h=digest(p)
            if h in hashes:raise ValueError(f"Duplicate bytes at {i}")
            ids.add(cid.lower());hashes.add(h)
            items.append((r,p,h))
    if not items:raise ValueError("Empty manifest")
    return items

def prepare(path, dest, fps, expected):
    frames,wave,meta=decode(path,fps)
    f=face_samples(frames,fps)[0]
    a=sound_samples(wave)[0]
    samples={"metadata":np.array(meta)}
    if len(f):samples["video_samples"]=f
    if len(a):samples["audio_samples"]=a
    dest.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(dest/"features.npz",**samples)
    return dict(mode="B3" if len(f) and len(a) else "B1" if len(f) else "B2" if len(a) else "NONE",
                sha256=expected,pipeline_id="scratch-"+fingerprint(fps))

def extract(args):
    items=manifest(args.manifest)
    run=Runner(args)
    root=args.out
    root.mkdir(exist_ok=True,parents=True)
    pid=("scratch-" if args.cmd=="prepare" else "")+fingerprint(args.fps)
    rows=[];counts={};index=[]
    for i,(r,path,h) in enumerate(items,1):
        dest=root/r["clip_id"]
        part=dest/"clip.json"
        print(i,len(items),r["clip_id"],flush=True)
        if part.exists() and (dest/"features.npz").exists():
            rec=json.loads(part.read_text(encoding="utf8"))
            if rec["sha256"]!=h or rec["pipeline_id"]!=pid:raise ValueError("Mismatched cache. Use new --out")
        else:
            rec=prepare(path,dest,args.fps,h) if args.cmd=="prepare" else run.process(path,dest,cache=True)
            dump(part,rec)
        counts[rec["mode"]]=counts.get(rec["mode"],0)+1
        index.append({k:r[k] for k in ("clip_id","group_id","split","y_v","y_a")}|{"mode":rec["mode"]})
        if args.cmd=="extract" and rec["mode"]=="B3":
            v,a=rec["video"],rec["audio"]
            rows.append([r[k] for k in ("clip_id","group_id","split","y_v","y_a")]+[v["logit"],a["logit"],v["quality"],a["quality"],0,""])
    file=root/"scores.csv"
    with file.open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f);w.writerow(fusion.COLS);w.writerows(rows)
    dump(root/"index.json",dict(pipeline_id=pid,manifest_sha256=digest(args.manifest),scores_sha256=digest(file),counts=counts,items=index))
    print(counts)

def apply_fusion(rec,path):
    report=json.loads(path.read_text(encoding="utf8"))
    if (report.get("schema")!="eng03.fusion.4.4" or report.get("synthetic") is not False or
        report.get("pipeline_id")!=rec["pipeline_id"] or report.get("scope")!="paired_clips_only"):
        raise ValueError("Incompatible or demo fusion report")
    if rec["mode"]!="B3":return
    v,a=rec["video"],rec["audio"]
    x=np.array([[0.,0.,v["logit"],a["logit"],v["quality"],a["quality"],0.,0.]])
    name=report["selected"]
    if name not in ("M3","M4"):raise ValueError("This profile has no sync adapter")
    model=report["models"][name]
    weights=np.asarray(model["weights"],dtype=float)
    T=float(model["temperature"])
    if not np.isfinite(weights).all() or not 0<T<1e4 or weights.shape!=(3 if name=="M3" else 5,):raise ValueError("Invalid parameters")
    z=fusion.logits(x,weights,name)[0][0]
    rec.update(model=name,p1=float(fusion.sigmoid(z/T)),scope="experimental",fusion_sha256=digest(path),temperature=T)
    if name=="M4":rec["g"]=float(fusion.sigmoid(weights[0]+weights[1]*v["quality"]+weights[2]*a["quality"]))

def main():
    cli=argparse.ArgumentParser()
    sub=cli.add_subparsers(dest="cmd",required=True)
    for cmd in ("analyze","prepare","extract","fit"):
        p=sub.add_parser(cmd)
        p.add_argument("--out",type=Path,required=True)
        if cmd=="fit":
            p.add_argument("--negative-weight",type=int,choices=[1,2],default=1)
            p.add_argument("--cache",type=Path,required=True)
            continue
        p.add_argument("--models",type=Path,default=Path("models"))
        p.add_argument("--device",choices=["auto","cpu","cuda"],default="auto")
        p.add_argument("--fps",type=int,choices=range(1,6),default=2)
        p.add_argument("--batch",type=int,choices=range(1,9),default=1)
        if cmd=="analyze":
            p.add_argument("--clip",type=Path,required=True)
            p.add_argument("--report",type=Path)
            p.add_argument("--xai",action="store_true")
        else:p.add_argument("--manifest",type=Path,required=True)
    args=cli.parse_args()
    torch.set_num_threads(min(4,os.cpu_count() or 1));cv2.setNumThreads(2)
    if args.cmd in ("extract","prepare"):return extract(args)
    if args.cmd=="fit":
        src=args.cache/"scores.csv"
        idx=json.loads((args.cache/"index.json").read_text(encoding="utf8"))
        if idx["pipeline_id"].startswith("scratch-"):raise ValueError("Use extract, not prepare, for Fusion")
        if digest(src)!=idx["scores_sha256"]:raise ValueError("Cache mismatch")
        report=fusion.run(src,False,args.negative_weight)
        report.update(pipeline_id=idx["pipeline_id"],manifest_sha256=idx["manifest_sha256"],coverage=idx["counts"])
        args.out.mkdir(parents=True,exist_ok=False)
        dump(args.out/"fusion_report.json",report)
        print("Validation choice:",report["selected"])
    else:
        args.out.mkdir(parents=True,exist_ok=False)
        rec=Runner(args).process(args.clip,args.out,explain=args.xai)
        if args.report:apply_fusion(rec,args.report)
        dump(args.out/"clip.json",rec)
        print(rec["mode"],rec["scope"],"P1",rec["p1"])
    if torch.cuda.is_available():print("Peak allocated MiB",round(torch.cuda.max_memory_allocated()/2**20,1))

if __name__=="__main__":main()
