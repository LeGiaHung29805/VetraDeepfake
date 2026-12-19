"""Fixed paired test set. No refitting or selection using test labels."""
from pathlib import Path
import argparse, json, csv
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score, roc_curve
from fusion import load, target, sigmoid, logits, metrics
from assets import digest

def stat(y,p):
    o={"n":len(y),"positives":int(y.sum())}
    if len(np.unique(y))!=2:
        return o|{"reason":"Both classes required"}
    f,t,_=roc_curve(y,p)
    i=np.argmin(abs(f+t-1))
    return o|metrics(y,p)|{"ap":float(average_precision_score(y,p)),
        "roc_auc":float(roc_auc_score(y,p)),"eer_approx":float((f[i]+1-t[i])/2)}

FPR_LIMIT = 0.02

def select_threshold(y, p):
    # Descending thresholds keep tied scores together. Prefer the highest
    # threshold on equal recall and never select a no-alert solution.
    fpr, recall, thresholds = roc_curve(y, p, drop_intermediate=False)
    valid = np.flatnonzero((fpr <= FPR_LIMIT) & (recall > 0))
    if not valid.size:
        return None
    return float(thresholds[valid[np.argmax(recall[valid])]])

def alert_stats(y, p, threshold):
    alert = p >= threshold
    fp = int(np.sum(alert & (y == 0)))
    tp = int(np.sum(alert & (y == 1)))
    negatives = int(np.sum(y == 0))
    positives = int(np.sum(y == 1))
    fpr = fp / negatives
    return dict(fp=fp, tn=negatives-fp, tp=tp, fn=positives-tp,
                fpr=fpr, meets_fpr_limit=fpr <= FPR_LIMIT,
                recall=tp/positives, fdr=fp/(tp+fp) if tp+fp else None)

def compare(cache,report):
    ix=json.loads((cache/"index.json").read_text(encoding="utf8"))
    r=json.loads(report.read_text(encoding="utf8"))
    src=cache/"scores.csv"
    if (r["input_sha256"]!=digest(src) or r["manifest_sha256"]!=ix["manifest_sha256"]
        or r["pipeline_id"]!=ix["pipeline_id"] or r["schema"]!="eng03.fusion.4.4"):
        raise ValueError("Split or pipeline mismatch")
    data,demo=load(src)
    x=data["test"]
    y=target(x)
    with src.open(encoding="utf-8-sig",newline="") as f:
        groups=np.array([a["group_id"] for a in csv.DictReader(f) if a["split"]=="test"])
    g=np.unique(groups)
    v,a=sigmoid(x[:,2]),sigmoid(x[:,3])
    probs={"M1C":v,"M2B":a,"mean":(v+a)/2,"soft_or":1-(1-v)*(1-a)}
    operating = {}
    val = data["validation"]
    for name in ("M3","M4"):
        m=r["models"][name]
        weights = np.array(m["weights"])
        vp = sigmoid(logits(val,weights,name)[0]/m["temperature"])
        threshold = select_threshold(target(val), vp)
        probs[name]=sigmoid(logits(x,weights,name)[0]/m["temperature"])
        point = operating[name] = dict(threshold=threshold, fpr_limit=FPR_LIMIT)
        if threshold is None:
            point["reason"] = "No positive validation recall within FPR limit"
            continue
        point["validation"] = alert_stats(target(val), vp, threshold)
        point["test"] = alert_stats(y, probs[name], threshold)
    res={"synthetic":bool(demo or r["synthetic"]),"input_sha256":r["input_sha256"],
         "threshold":0.5,"test_groups":len(g),"coverage":{},
         "fusion_alerts":operating,
         "per_channel_raw":{"M1C_yV":stat(x[:,0],v),"M2B_yA":stat(x[:,1],a)},
         "paired_any_tampering":{k:stat(y,p) for k,p in probs.items()}}
    for u in (0,1):
        for b in (0,1):
            mask=(x[:,0]==u)&(x[:,1]==b)
            rows=[s for s in ix["items"] if s["split"]=="test" and int(s["y_v"])==u and int(s["y_a"])==b]
            res["coverage"][f"V{u}A{b}"]={"total":len(rows),"paired":int(mask.sum()),
                "error_rate":{k:float(np.mean((p[mask]>=.5)!=y[mask])) if mask.any() else None for k,p in probs.items()}}
    # Paired cluster bootstrap. No reselection of family, threshold or temperature.
    if len(g)>=10 and not res["synthetic"]:
        rng=np.random.default_rng(44)
        by_group=[np.flatnonzero(groups==k) for k in g]
        diffs=[]
        for _ in range(2000):
            idx=np.concatenate([by_group[i] for i in rng.integers(0,len(g),len(g))])
            if len(np.unique(y[idx]))<2:continue
            f=[metrics(y[idx],probs[k][idx])["macro_f1"] for k in ("M4","M3")]
            diffs.append(f[0]-f[1])
        res["delta_macro_f1_M4_minus_M3"]={"seed":44,"valid_resamples":len(diffs),
            "percentile_95":np.percentile(diffs,[2.5,97.5]).tolist() if len(diffs)>=1900 else None}
    else:res["bootstrap_skip"]="Synthetic data or fewer than 10 test groups"
    return res

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    for key in ("cache","report","out"):cli.add_argument("--"+key,type=Path,required=True)
    args=cli.parse_args()
    result=compare(args.cache,args.report)
    with args.out.open("x",encoding="utf8") as f:json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    print("Paired test comparison",args.out,"synthetic =",result["synthetic"])


