"""Run one locally trained branch on a new clip, independently of frozen-model Fusion."""
import argparse,json
from pathlib import Path
import numpy as np
import torch
from train import preprocess,make_model
from media import digest,decode,face_samples,sound_samples,fingerprint
from fusion import sigmoid
from pipeline import dump

def predict(clip,run,fps,device):
    report=json.loads((run/'train_report.json').read_text(encoding='utf8'))
    if report['schema']!='eng03.train.4.4' or report['pipeline_id'] not in [fingerprint(fps),'scratch-'+fingerprint(fps)]:
        raise ValueError('Wrong train schema or preprocessing, check --fps')
    name=report['model']
    frames,wav,meta=decode(clip,fps)
    if name=='M0':
        p=report['parameters']
        scaled=(np.log1p(meta)-p['mean'])/p['scale']
        z=[float(np.dot(scaled,p['weights'])+p['bias'])]
        ts=[]
    else:
        if name not in ('M1A','M1B','M2A'):raise ValueError('Unknown branch')
        if digest(run/'best.pt')!=report['checkpoint_sha256']:raise ValueError('Checkpoint mismatch')
        x,ts,*_=sound_samples(wav) if name=='M2A' else face_samples(frames,fps)
        net=make_model(name,pretrained=False)
        net.load_state_dict(torch.load(run/'best.pt',map_location='cpu',weights_only=True))
        net.eval().to(device)
        with torch.inference_mode():
            z=[float(net(preprocess(x[i:i+1],name).to(device)).item()) for i in range(len(x))]
    return dict(schema="eng03.branch.4.4",model=name,clip_sha256=digest(clip),times_s=ts,logits=z,
                score=float(sigmoid(np.mean(z)/report['temperature'])) if z and not report['synthetic'] else None,
                synthetic_training=report['synthetic'],status="OK" if z else "ABSTAIN")

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--clip",type=Path,required=True)
    cli.add_argument("--run",type=Path,required=True)
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--device",choices=["cuda","cpu"],default="cuda" if torch.cuda.is_available() else "cpu")
    cli.add_argument("--fps",type=int,choices=range(1,6),default=2)
    a=cli.parse_args()
    torch.set_num_threads(3)
    if a.out.exists():raise FileExistsError(a.out)
    dump(a.out,predict(a.clip,a.run,a.fps,a.device))
