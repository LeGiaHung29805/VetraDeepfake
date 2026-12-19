"""Private Kaggle CPU outputs, lossless RGB crops and audio windows only."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv, json, tempfile, zlib, hashlib, sys, time
import cv2
from assets import digest
from media import decode, face_samples, sound_samples, fingerprint
from lavdf_dev import prepare

MANIFEST='9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581'
PARTS=3
FPS=2

def media_hash():
    text=Path(__file__).with_name('media.py').read_text(encoding='utf8')
    return hashlib.sha256(text.encode()).hexdigest()

def extract(path):
    frames,wave,meta=decode(path,FPS)
    faces=face_samples(frames,FPS)[0]
    audio=sound_samples(wave)[0]
    return meta,digest(path),faces,audio

def build(root,out,part):
    if part not in range(PARTS):
        raise ValueError('Invalid part')
    cv2.setNumThreads(1)
    meta=next(root.rglob('metadata.json'))
    with tempfile.TemporaryDirectory() as tmp:
        split=prepare(meta,Path(tmp),False)
        if split['manifest_sha256']!=MANIFEST:
            raise ValueError('Different manifest')
        with open(Path(tmp)/'manifest.csv',newline='') as f:
            rows=list(csv.DictReader(f))[part::PARTS]
    base=f'vetra-2fps-{part}'
    report=dict(schema='vetra.rgb-pcm.1',part=part,parts=PARTS,fps=FPS,
                manifest_sha256=MANIFEST,pipeline_id='scratch-'+fingerprint(FPS),
                media_sha256=media_hash(),
                opencv=cv2.__version__,items=[],files={})
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(0,len(rows),96):
            group=rows[i:i+96]
            paths=[meta.parent/r['path'] for r in group]
            buffers={'video':bytearray(),'audio':bytearray()}
            for j in range(0,len(group),4):
                for row,(values,sha,faces,audio) in zip(group[j:j+4],pool.map(extract,paths[j:j+4])):
                    row.pop('path')
                    row.update(metadata=values,sha256=sha,mode='B3' if len(faces) and len(audio)
                               else 'B1' if len(faces) else 'B2' if len(audio) else 'NONE')
                    for channel,x in [('video',faces),('audio',audio)]:
                        if len(x):
                            buf=buffers[channel]
                            row[channel]=[f'{base}-{i}-{channel}',len(buf),len(x)]
                            buf.extend(x.tobytes())
                    report['items'].append(row)
            for channel,buf in buffers.items():
                if buf:
                    key=f'{base}-{i}-{channel}'
                    (out/(key+'.z')).write_bytes(zlib.compress(buf,1))
                    report['files'][key]=[len(buf),hashlib.sha256(buf).hexdigest()]
            print(base,len(report['items']),len(rows),round(time.monotonic()-start),flush=True)
    (out/(base+'.json')).write_text(json.dumps(report))
    (out/(base+'.md')).write_text(f"Private CPU cache part {part}, {len(rows)} clips, {time.monotonic()-start:.0f}s. Reuse only with manifest {MANIFEST} and matching media.py. No model inference.")
    print('CACHE_COMPLETE',base,len(report['items']),flush=True)

if __name__=='__main__':
    build(Path('/kaggle/input'),Path('/kaggle/working'),int(sys.argv[1]))
