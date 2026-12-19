"""ENG03 4.4. Learn late fusion on paired clip logits. Python 3.10+ and NumPy."""
import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np

COLS = "clip_id group_id split y_v y_a z_v z_a q_v q_a sync_valid sync_score".split()
PARTS = ["train", "validation", "calibration", "test"]

def synthetic():
    rng = np.random.default_rng(43)
    for i in range(240):
        y = np.array([(i // 2) % 2, i % 2])
        q = rng.uniform(.15, 1, 2)
        z = (2*y-1)*q*2 + rng.normal(0, 1.4, 2)
        m = int(i % 3 != 0)
        sync = rng.normal(float(y.max()), 1.2) if m else ""
        yield ["demo_"+str(i), "g"+str(i//4), PARTS[int(i>=144)+int(i>=184)+int(i>=204)], *y, *z, *q, m, sync]

def load(path):
    rows = {p: [] for p in PARTS}
    seen, groups = set(), {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if next(reader, []) != COLS:
            raise ValueError("Header or column order differs from README")
        for line, row in enumerate(reader, 2):
            if len(row) != len(COLS):
                raise ValueError(f"Wrong column count at {line}")
            clip, group, part, v, a, zv, za, qv, qa, m, sync = (s.strip() for s in row)
            if not clip or not group or clip in seen or part not in rows:
                raise ValueError(f"Missing ID, duplicate clip or bad split at {line}")
            if groups.setdefault(group, part) != part:
                raise ValueError(f"Group overlaps splits at {line}")
            seen.add(clip)
            if any(t not in ("0","1") for t in (v,a,m)) or (m=="1") != bool(sync):
                raise ValueError(f"Invalid labels or sync mask at {line}")
            x = np.array([v,a,zv,za,qv,qa,m,sync or 0],dtype=float)
            if not np.isfinite(x).all() or np.any((x[4:6]<0)|(x[4:6]>1)):
                raise ValueError(f"Non-finite input or invalid quality at {line}")
            rows[part].append(x)
    for p, r in rows.items():
        if not r or len({max(x[0],x[1]) for x in r}) != 2:
            raise ValueError("Both binary classes needed in "+p)
    return {p:np.stack(r) for p,r in rows.items()}, any(k.startswith('demo_') for k in seen)

def sigmoid(z):
    return np.exp(-np.logaddexp(0., -z))

def target(x):
    return x[:,:2].max(axis=1)

def loss(y,z):
    return float(np.mean(np.logaddexp(0.,z)-y*z))

def logits(x,w,kind):
    zv,za,qv,qa,m,s = x[:,2:].T
    bias = np.ones(len(x))
    if kind=="M3":
        jac = np.column_stack([bias,zv,za])
        return jac @ w, jac
    # M4 parameters: gate intercept, visual and audio quality weights, shift, sync weight
    q = np.column_stack([bias,qv,qa])
    g = sigmoid(q @ w[:3])
    sync = np.where(m==1,s,0.) if kind=="M4_sync" else np.zeros_like(s)
    z = g*zv + (1-g)*za + w[3] + w[4]*sync
    jac = np.column_stack([q*(g*(1-g)*(zv-za))[:,None],bias,sync])
    return z,jac

def fit(train,val,kind,negative_weight=1.):
    w = np.zeros(3 if kind=="M3" else 5)
    y = target(train)
    weights = np.where(y==0,negative_weight,1.)
    best = (float("inf"),None,0)
    for step in range(1,801):
        z,j = logits(train,w,kind)
        w -= .08 * (j.T @ ((sigmoid(z)-y)*weights)/weights.sum() + .001*w)
        score = loss(target(val),logits(val,w,kind)[0])
        if score < best[0]:
            best = score,w.copy(),step
    return best

def metrics(y,p):
    pred = p>=.5
    f = [2*np.sum((pred==k)&(y==k))/(np.sum(pred==k)+np.sum(y==k)) for k in (0,1)]
    return {"macro_f1":float(np.mean(f)), "brier":float(np.mean((p-y)**2))}

def run(path,demo,negative_weight=1.):
    rows, synthetic_ids = load(path)
    tr,va,ca,te = (rows[k] for k in PARTS)
    kinds = ["M3","M4"]
    if tr[:,6].sum() >= 2 and np.ptp(tr[tr[:,6]==1,7])>0:
        kinds.append("M4_sync")
    models = {k:fit(tr,va,k,negative_weight) for k in kinds}
    selected = min(models,key=lambda k:models[k][0])
    # The family is selected on validation, before calculating test metrics.
    result = {"schema":"eng03.fusion.4.4","synthetic":bool(demo or synthetic_ids),
              "input_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
              "counts":{k:len(rows[k]) for k in PARTS},"selected":selected,"negative_weight":negative_weight,
              "models":{},"threshold":.5,"scope":"paired_clips_only"}
    for kind,(val,w,step) in models.items():
        z = logits(ca,w,kind)[0]
        temp = float(min(np.geomspace(.1,10.,201),key=lambda t:loss(target(ca),z/t)))
        p = sigmoid(logits(te,w,kind)[0]/temp)
        result["models"][kind] = dict(weights=w.tolist(),step=step,validation_nll=val,
            temperature=temp,**metrics(target(te),p))
    v,a = sigmoid(te[:,2]),sigmoid(te[:,3])
    result["baselines"] = {"mean":metrics(target(te),(v+a)/2),"soft_or":metrics(target(te),1-(1-v)*(1-a))}
    return result

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    arg=cli.add_mutually_exclusive_group(required=True)
    arg.add_argument("--demo",action="store_true")
    arg.add_argument("--input",type=Path)
    cli.add_argument("--out",type=Path,required=True,help="New directory for the report")
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    path=args.input
    if args.demo:
        path=args.out/"scores_demo.csv"
        with path.open("w",newline="",encoding="utf8") as f:
            writer=csv.writer(f)
            writer.writerow(COLS)
            writer.writerows(synthetic())
    report=run(path,args.demo)
    dest=args.out/"fusion_report.json"
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf8")
    print("SYNTHETIC DATA ONLY" if report["synthetic"] else "Local CSV - provenance not verified",dest)

