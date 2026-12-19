from pathlib import Path
import json,tempfile
import time,collections,gc
from cache_reader import restore
report={}
for channel in ['metadata','audio','video']:
    with tempfile.TemporaryDirectory() as tmp:
        start=time.monotonic()
        ix,arrays=restore(Path('/kaggle/input'),Path(tmp),channel)
        report[channel]=dict(clips=len(arrays),seconds=time.monotonic()-start,bytes=sum(x.nbytes for x in arrays.values()))
        print(channel,report[channel],flush=True)
        del arrays
        gc.collect()
report['modes']=dict(collections.Counter(r['mode'] for r in ix['items']))
report['manifest']=ix['manifest_sha256']
Path('/kaggle/working/verified.json').write_text(json.dumps(report))
