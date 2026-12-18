"""Measure the archived M1A V1 on the same visual cache as M1B."""
import json, tempfile
from pathlib import Path

EXPECTED='387c2a87b056ab5d712dfafdd43a40feb04afca74bd25c155203facbdd8c7dda'

def run(root,out,archive):
    import torch, numpy as np
    from cache_reader import restore
    from assets import digest
    from train import make_model,preprocess
    from evaluate import select_threshold,alert_stats,stat
    from fusion import sigmoid
    torch.set_num_threads(2)
    weights=archive/'best.pt'
    if digest(weights)!=EXPECTED:raise ValueError('Checkpoint mismatch')
    report=json.loads((weights.parent/'train_report.json').read_text())
    assert report['checkpoint_sha256']==EXPECTED and not report['synthetic']
    model=make_model('M1A',pretrained=False)
    model.load_state_dict(torch.load(weights,map_location='cpu',weights_only=True))
    model.eval().cuda()
    print('Verified V1 M1A checkpoint. Loading video cache.',flush=True)
    with tempfile.TemporaryDirectory() as tmp,torch.inference_mode():
        ix,arrays=restore(root,Path(tmp),'video',{'validation','test'})
        assert ix['pipeline_id']=='scratch-'+report['pipeline_id']
        assert ix['manifest_sha256']==report['manifest_sha256']
        result=dict(checkpoint_sha256=EXPECTED,manifest_sha256=ix['manifest_sha256'],target='y_v')
        scores={}
        for split in ['validation','test']:
            rows=[r for r in ix['items'] if r['split']==split and r['mode'] in ('B1','B3')]
            assert len(rows)==report['counts'][split]
            y=np.array([int(r['y_v']) for r in rows])
            z=[]
            for r in rows:
                a=arrays[r['clip_id']]
                values=[]
                for i in range(0,len(a),report['batch']):
                    values.extend(model(preprocess(a[i:i+report['batch']],'M1A').cuda()).flatten().cpu().tolist())
                z.append(np.mean(values))
            p=sigmoid(np.array(z)/report['temperature'])
            if split=='validation':
                threshold=select_threshold(y,p)
                if threshold is None:raise ValueError('No feasible threshold')
                result['threshold']=threshold
            result[split]=alert_stats(y,p,threshold)
            result[split]['ap']=stat(y,p)['ap']
            scores[split]=[(r['clip_id'],int(label),float(prob)) for r,label,prob in zip(rows,y,p)]
            print(split,result,flush=True)
            (out/'m1a_alerts.json').write_text(json.dumps(result,indent=2))
            (out/'m1a_scores.json').write_text(json.dumps(scores))

if __name__=='__main__':
    from package_cache import package,USER
    sources=[USER+'/vetra-cache-2fps-'+str(i) for i in range(3)]
    entry="from measure_m1a import run\nroot=Path('/kaggle/input')\nrun(root,Path('/kaggle/working'),next(root.rglob('best.pt')).parent)"
    dest=package('vetra-m1a-v1-alerts','assets cache_parts cache_reader evaluate fusion lavdf_dev measure_m1a media pipeline train',entry,sources)
    path=dest/'kernel-metadata.json'
    meta=json.loads(path.read_text())
    meta['dataset_sources']=[USER+'/vetra-m1a-v1-weights']
    path.write_text(json.dumps(meta))
