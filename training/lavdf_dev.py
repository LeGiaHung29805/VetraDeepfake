"""LAV-DF Balanced v1 development split. Never uses official test for tuning."""
from pathlib import Path
import csv, json, random, shutil, hashlib
from collections import Counter

def prepare(metadata, out, copy=True):
    raw = metadata.read_bytes()
    if hashlib.sha256(raw).hexdigest() != '35e2f19f4ca0db51e9dd2770d2d88ce3563eb8654c65eb19c9762620b3b6ec76':
        raise ValueError("Unexpected dataset revision")
    rows = json.loads(raw)
    sources = {}
    for r in rows:
        key = r['original'] or r['file']
        if sources.setdefault(key,r['split']) != r['split']:
            raise ValueError("Cross-split source")
    keys = sorted(k for k,v in sources.items() if v=='train')
    random.Random(44).shuffle(keys)
    n = len(keys)//8
    splits = {k:('calibration' if i<n else 'test' if i<2*n else 'train') for i,k in enumerate(keys)}
    out.mkdir(exist_ok=True,parents=True)
    counts = Counter()
    hashes = set()
    with (out/'inventory.csv').open('w',newline='') as inv, (out/'manifest.csv').open('w',newline='') as mf:
        a,b = csv.writer(inv), csv.writer(mf)
        a.writerow('clip_id path source_id person_ids y_v y_a'.split())
        b.writerow('clip_id path group_id split y_v y_a'.split())
        for r in rows:
            if r['split']=='test':
                continue
            key = r['original'] or r['file']
            part = 'validation' if r['split']=='dev' else splits[key]
            path = Path(r['file'])
            if path.is_absolute() or '..' in path.parts or path.parts[0]!=r['split']:
                raise ValueError('Invalid clip path')
            group = hashlib.sha256(key.encode()).hexdigest()
            cid = r['split']+'_'+path.stem
            v,s = int(r['modify_video']),int(r['modify_audio'])
            if copy:
                src = metadata.parent/path
                sha = hashlib.sha256(src.read_bytes()).digest()
                if sha in hashes:
                    raise ValueError('Duplicate bytes '+cid)
                hashes.add(sha)
                (out/path).parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(src,out/path)
            a.writerow([cid,r['file'],key,'',v,s])
            b.writerow([cid,r['file'],group,part,v,s])
            counts[part,v,s]+=1
    assert len(counts)==16
    return {'counts':{f'{p}_V{v}A{s}':c for (p,v,s),c in sorted(counts.items())},
            'manifest_sha256':hashlib.sha256((out/'manifest.csv').read_bytes()).hexdigest(),
            'byte_checked':len(hashes),'identity_verified':False,'seed':44,'official_test_used':False}

if __name__=='__main__':
    print(json.dumps(prepare(Path('artifacts/lavdf-audit/metadata.json'),Path('data/private/lavdf-dev44'),False)))
