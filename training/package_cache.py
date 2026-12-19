"""Generate separate CPU scripts. Never push or update the live GPU job."""
from pathlib import Path
import json,base64,zlib

ROOT=Path(__file__).resolve().parent
USER='legiahung2908'
def package(slug,names,entry,inputs=()):
    code={n+'.py':(ROOT/(n+'.py')).read_text(encoding='utf8') for n in names.split()}
    payload=base64.b64encode(zlib.compress(json.dumps(code).encode())).decode()
    dest=ROOT.parent/'artifacts'/slug
    dest.mkdir(exist_ok=True)
    script=f"""from pathlib import Path
import json,base64,zlib,tempfile,sys
src=Path(tempfile.mkdtemp())
for name,body in json.loads(zlib.decompress(base64.b64decode('{payload}'))).items():
    (src/name).write_text(body,encoding='utf8')
sys.path.insert(0,str(src))
{entry}
"""
    (dest/'job.py').write_text(script,encoding='utf8')
    metadata=dict(id=USER+'/'+slug,title=slug.replace('-',' ').title(),language='python',
                  kernel_type='script',code_file='job.py',is_private=True,enable_gpu=bool(inputs),
                  enable_internet=False,kernel_sources=list(inputs),competition_sources=[],
                  dataset_sources=[] if inputs else ['sohailasaberi/lav-df-balanced-subset'])
    (dest/'kernel-metadata.json').write_text(json.dumps(metadata),encoding='utf8')
    return dest

if __name__=='__main__':
    for part in range(3):
        package(f'vetra-cache-2fps-{part}','media assets lavdf_dev cache_parts',
                f"from cache_parts import build\nbuild(Path('/kaggle/input'),Path('/kaggle/working'),{part})")
    dest=package('vetra-verify-cache-2fps','cache_parts cache_reader media lavdf_dev assets',
                 (ROOT/'verify_cache.py').read_text(encoding='utf8'),
                 [USER+'/vetra-cache-2fps-'+str(i) for i in range(3)])
    path=dest/'kernel-metadata.json'
    meta=json.loads(path.read_text())
    meta['enable_gpu']=False
    path.write_text(json.dumps(meta))
