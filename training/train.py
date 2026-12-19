"""Single-channel experiments M0, M1A, M1B and M2A on cached paired-video datasets."""
from pathlib import Path
import argparse, json, random, os
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from sklearn.metrics import average_precision_score,roc_auc_score,f1_score,roc_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from pipeline import dump
from fusion import sigmoid,loss,PARTS

class SmallCNN(nn.Module):
    def __init__(self,channels):
        super().__init__()
        layers=[]
        for n in [32,64,128,256]:
            layers.extend([nn.Conv2d(channels,n,3,padding=1,bias=False),nn.BatchNorm2d(n),nn.ReLU(),nn.MaxPool2d(2)])
            channels=n
        self.net=nn.Sequential(*layers,nn.AdaptiveAvgPool2d(1),nn.Flatten(),nn.Dropout(.3),nn.Linear(256,1))
    def forward(self,x):return self.net(x)

def mel_filters():
    hz=700*(10**(torch.linspace(0,2595*np.log10(1+8000/700),66)/2595)-1)
    f=torch.linspace(0,8000,257)[None,:]
    lo,mid,hi=[a[:,None] for a in (hz[:-2],hz[1:-1],hz[2:])]
    return torch.minimum((f-lo)/(mid-lo),(hi-f)/(hi-mid)).clamp(min=0)

def preprocess(data,name):
    x=torch.as_tensor(data,dtype=torch.float32)
    if name=="M2A":
        stft=torch.stft(x[:,:64000],512,160,win_length=400,window=torch.hann_window(400),return_complex=True)
        m=torch.log((mel_filters()@stft.abs().square()).clamp_min(1e-6))
        return ((m-m.mean((1,2),keepdim=True))/m.std((1,2),keepdim=True).clamp_min(1e-5))[:,None]
    n=224 if name=="M1B" else 128
    x=F.interpolate(x.permute(0,3,1,2)/255,size=(n,n),mode='bilinear',align_corners=False,antialias=True)
    if name=="M1B":
        return (x-torch.tensor([.485,.456,.406])[None,:,None,None])/torch.tensor([.229,.224,.225])[None,:,None,None]
    return 2*x-1

def make_model(name,pretrained=True):
    if name=="M1B":
        from torchvision.models import efficientnet_b0,EfficientNet_B0_Weights
        model=efficientnet_b0(weights=EfficientNet_B0_Weights.DEFAULT if pretrained else None)
        model.features.requires_grad_(False)
        model.classifier[-1]=nn.Linear(model.classifier[-1].in_features,1)
        return model
    return SmallCNN(1 if name=="M2A" else 3)

def train(args):
    if getattr(args, "screen", None):
        from m1a_screen import screen
        return screen(args)
    random.seed(args.seed);np.random.seed(args.seed);torch.manual_seed(args.seed)
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    device="cuda" if args.device=="auto" and torch.cuda.is_available() else ("cpu" if args.device=="auto" else args.device)
    name=args.model
    chan="audio" if name=="M2A" else "video"
    packed=None
    if getattr(args,"stage",None):
        from cache_reader import restore
        index,packed=restore(args.cache,args.stage,"metadata" if name=="M0" else chan)
    else:
        index=json.loads((args.cache/"index.json").read_text(encoding="utf8"))
    data={k:[] for k in PARTS}
    groups={}
    for row in index["items"]:
        part=row["split"]
        if groups.setdefault(row["group_id"],part)!=part:raise ValueError("Split leakage")
        if name!="M0" and row["mode"] not in ("B3","B2" if chan=="audio" else "B1"):continue
        y=max(int(row["y_v"]),int(row["y_a"])) if name=="M0" else int(row["y_v" if chan=="video" else "y_a"])
        path=args.cache/row["clip_id"]/"features.npz"
        if not path.resolve().is_relative_to(args.cache.resolve()):raise ValueError("Bad clip ID")
        if packed is not None:
            path=row["clip_id"]
            if path not in packed:raise ValueError("Incomplete cache "+path)
        data[part].append((path,y))
    def labels(k):return np.array([y for _,y in data[k]],dtype=float)
    for k in PARTS:
        if len(set(labels(k)))!=2:raise ValueError("Both target classes required for "+k)
    args.out.mkdir(parents=True,exist_ok=False)
    report=dict(schema="eng03.train.4.4",model=name,seed=args.seed,device=device,
                manifest_sha256=index["manifest_sha256"],pipeline_id=index["pipeline_id"],
                counts={k:len(v) for k,v in data.items()},history=[],synthetic=args.synthetic or any(r["clip_id"].startswith("demo_") for r in index["items"]),
                batch=args.batch,accumulate=args.accumulate,epochs=args.epochs,tune=args.tune,patience=args.patience)
    if name=="M0":
        def matrix(k):
            vals=[]
            for path,_ in data[k]:
                if packed is not None:
                    vals.append(packed[path])
                    continue
                with np.load(path,allow_pickle=False) as d:vals.append(d['metadata'])
            return np.log1p(vals)
        model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=args.seed))
        model.fit(matrix('train'),labels('train'))
        scaler,lr=model.steps[0][1],model.steps[1][1]
        report['parameters']=dict(mean=scaler.mean_.tolist(),scale=scaler.scale_.tolist(),weights=lr.coef_[0].tolist(),bias=float(lr.intercept_[0]))
        def predict(k):return model.decision_function(matrix(k))
    else:
        net=make_model(name).to(device)
        fraction = labels("train").mean()
        weight = float((1-fraction)/fraction) if getattr(args,"balance",False) else 1.
        report["positive_weight"] = weight
        pos_weight = torch.tensor(weight,device=device)
        def samples(path):
            if packed is not None:return packed[path]
            with np.load(path,allow_pickle=False) as d:return d[chan+"_samples"]
        @torch.inference_mode()
        def predict(k):
            net.eval()
            if packed is not None:
                # One inference batch can include several clips. Reduce by clip only.
                totals=np.zeros(len(data[k]))
                lengths=[]
                pending=[]
                owners=[]
                def flush():
                    logits=net(preprocess(np.stack(pending),name).to(device)).flatten()
                    np.add.at(totals,owners,logits.cpu().numpy())
                    pending.clear()
                    owners.clear()
                for j,(path,_) in enumerate(data[k]):
                    frames=samples(path)
                    lengths.append(len(frames))
                    for frame in frames:
                        pending.append(frame)
                        owners.append(j)
                        if len(pending)>=max(16,args.batch):flush()
                if pending:flush()
                return totals/lengths
            out=[]
            for path,_ in data[k]:
                x=samples(path)
                scores=[]
                for i in range(0,len(x),args.batch):
                    scores.extend(net(preprocess(x[i:i+args.batch],name).to(device)).flatten().cpu().tolist())
                out.append(np.mean(scores))
            return np.array(out)
        best=-1.
        save=args.out/"best.pt"
        phases=[("initial",args.epochs,1e-3)]
        if name=="M1B" and args.tune:phases.append(("last_block",args.tune,1e-5))
        for phase,epochs,lr in phases:
            if phase=="last_block":
                net.load_state_dict(torch.load(save,map_location=device,weights_only=True))
                net.features[-1].requires_grad_(True)
            opt=torch.optim.AdamW((p for p in net.parameters() if p.requires_grad),lr=lr)
            amp=device=="cuda"
            scaler=torch.amp.GradScaler("cuda",enabled=amp)
            stale=0
            for epoch in range(epochs):
                net.train()
                if name=="M1B":net.features.eval() # keep batch statistics stable
                order=np.random.permutation(len(data["train"]))
                total=0.
                for step in range(0,len(order),args.batch*args.accumulate):
                    idx=order[step:step+args.batch*args.accumulate]
                    opt.zero_grad(set_to_none=True)
                    for first in range(0,len(idx),args.batch):
                        xx=[];yy=[]
                        for j in idx[first:first+args.batch]:
                            path,label=data["train"][j]
                            a=samples(path)
                            xx.append(a[random.randrange(len(a))]);yy.append(label)
                        x=preprocess(np.stack(xx),name).to(device)
                        with torch.autocast(device_type=device,enabled=amp):
                            y=net(x).flatten()
                            value=F.binary_cross_entropy_with_logits(y,y.new_tensor(yy),pos_weight=pos_weight,reduction="sum")/len(idx)
                        scaler.scale(value).backward()
                        total+=value.item()*len(idx)
                    scaler.step(opt);scaler.update()
                z=predict("validation")
                ap=float(average_precision_score(labels("validation"),z))
                report["history"].append(dict(phase=phase,epoch=epoch+1,loss=total/len(order),val_ap=ap))
                print(report["history"][-1],flush=True)
                if ap>best:
                    best=ap;stale=0
                    torch.save(net.state_dict(),save);report["best"]=report["history"][-1]
                else:stale+=1
                if stale>=args.patience:break
        net.load_state_dict(torch.load(save,map_location=device,weights_only=True))
    z=predict("calibration")
    temp=float(min(np.geomspace(.1,10.,201),key=lambda t:loss(labels("calibration"),z/t)))
    if getattr(args,"visual_alerts",False):
        from evaluate import select_threshold,alert_stats
        val_y=labels("validation")
        val_prob=sigmoid(predict("validation")/temp)
        threshold=select_threshold(val_y,val_prob)
        report["visual_alerts"]=dict(target="y_v",threshold=threshold)
        if threshold is not None:
            report["visual_alerts"]["validation"]=alert_stats(val_y,val_prob,threshold)
    yt=labels('test')
    prob=sigmoid(predict("test")/temp)
    if "visual_alerts" in report and threshold is not None:
        report["visual_alerts"]["test"]=alert_stats(yt,prob,threshold)
    fp,tp,_=roc_curve(yt,prob)
    i=np.argmin(abs(fp+tp-1))
    from assets import digest
    if name!="M0": report["checkpoint_sha256"]=digest(save)
    report.update(temperature=temp,macro_f1=float(f1_score(yt,prob>=.5,average="macro")),
        brier=float(np.mean((prob-yt)**2)),roc_auc=float(roc_auc_score(yt,prob)),
        ap=float(average_precision_score(yt,prob)),eer_approx=float((fp[i]+1-tp[i])/2),
        peak_mib=round(torch.cuda.max_memory_allocated()/1048576,1) if device=="cuda" else None)
    dump(args.out/"train_report.json",report)
    print(name,"report saved to",args.out)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--model",choices=["M0","M1A","M1B","M2A"],required=True)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--stage",type=Path,help="Stage packed Kaggle CPU cache here instead of reading per-clip NPZ")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--device",choices=["cpu","cuda","auto"],default="auto")
    p.add_argument("--epochs",type=int,default=10)
    p.add_argument("--batch",type=int,default=2)
    p.add_argument("--accumulate",type=int,default=4)
    p.add_argument("--tune",type=int,default=0)
    p.add_argument("--patience",type=int,default=3)
    p.add_argument("--seed",type=int,default=44)
    p.add_argument("--synthetic",action="store_true")
    p.add_argument("--balance",action="store_true",help="Weight positives by train negatives/positives for CNNs")
    p.add_argument("--visual-alerts",action="store_true")
    p.add_argument("--screen", nargs="+", choices=["E01","E02","E03","E03-W","E04"],
                   help="M1A only, packed 2 FPS cache. Train and validation only.")
    args=p.parse_args()
    if args.visual_alerts and args.model not in ("M1A","M1B"):p.error("Visual model required")
    if min(args.epochs,args.batch,args.accumulate,args.patience)<1 or args.tune<0:p.error("invalid training limits")
    train(args)
