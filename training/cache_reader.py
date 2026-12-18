"""Validate CPU outputs and stage only the requested modality on fast temporary disk."""
from pathlib import Path
import json, hashlib, zlib, re, shutil
import numpy as np
from cache_parts import PARTS, MANIFEST, FPS, media_hash
from media import fingerprint, AUDIO_LEN
from assets import digest

def restore(root, stage, channel, splits=None):
    pid='scratch-'+fingerprint(FPS)
    rows=[None]*CLIPS
    files={}
    versions=set()
    sources=set()
    for n in range(PARTS):
        base=f'vetra-2fps-{n}'
        matches=list(root.rglob(base+'.json'))
        if len(matches)!=1:
            raise ValueError('Missing or ambiguous '+base)
        p=matches[0]
        ix=json.loads(p.read_text())
        expected=dict(schema='vetra.rgb-pcm.1',part=n,parts=PARTS,fps=FPS,
                      manifest_sha256=MANIFEST,pipeline_id=pid,
                      media_sha256=media_hash())
        if any(ix.get(k)!=v for k,v in expected.items()) or len(ix['items'])!=len(rows)//PARTS:
            raise ValueError('Incompatible '+base)
        versions.add(ix['opencv'])
        for key,(size,sha) in ix['files'].items():
            if not re.fullmatch(base+r'-[0-9]+-(video|audio)',key):
                raise ValueError('Bad chunk key')
            if key.endswith('-'+channel):
                files[key]=(p.parent/(key+'.z'),size,sha)
        rows[n::PARTS]=ix['items']
    if len(versions)!=1 or len({r['clip_id'] for r in rows})!=len(rows):
        raise ValueError('Mixed versions or duplicate clips')
    if splits is not None:
        rows=[r for r in rows if r['split'] in splits]
        keys={r[channel][0] for r in rows if channel in r and channel!='metadata'}
        files={k:files[k] for k in keys}
    stage.mkdir(parents=True,exist_ok=True)
    needed=sum(size for _,size,_ in files.values())
    if needed>shutil.disk_usage(stage).free:
        raise OSError('Not enough temporary space')
    maps={}
    for key,(path,size,sha) in files.items():
        dest=stage/key
        if not dest.exists():
            data=zlib.decompress(path.read_bytes())
            if len(data)!=size or hashlib.sha256(data).hexdigest()!=sha:
                raise ValueError('Damaged chunk '+key)
            dest.write_bytes(data)
            del data
        elif dest.stat().st_size!=size or digest(dest)!=sha:
            raise ValueError('Stale staging file '+key)
        maps[key]=np.memmap(dest,dtype=np.uint8,mode='c')
    samples={}
    for r in rows:
        if r['sha256'] in sources:
            raise ValueError('Duplicate bytes')
        sources.add(r['sha256'])
        cid=r['clip_id']
        if channel=='metadata':
            samples[cid]=np.array(r['metadata'])
        elif channel in r:
            key,offset,count=r[channel]
            shape=(count,256,256,3) if channel=='video' else (count,AUDIO_LEN)
            samples[cid]=np.ndarray(shape,dtype=np.uint8 if channel=='video' else np.float32,
                                    buffer=maps[key],offset=offset)
    return dict(items=rows,pipeline_id=pid,manifest_sha256=MANIFEST),samples

CLIPS=14760
