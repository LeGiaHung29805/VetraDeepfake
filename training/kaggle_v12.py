"""Build a private Kaggle script from an explicit list of research sources."""
import base64,json,zlib
from pathlib import Path

def build():
    root=Path(__file__).parent
    files={name+'.py':(root/(name+'.py')).read_text(encoding='utf8') for name in
           'assets evaluate fusion lavdf_dev media pipeline predict train'.split()}
    probe=base64.b64encode((root.parent/'tests/fixtures/example/probe.mp4').read_bytes()).decode()
    payload=base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
    dest=root.parent/'artifacts/vetra-v12'
    dest.mkdir(parents=True,exist_ok=True)
    job=(root/'run_v12.py').read_text(encoding='utf8')
    code=f"""from pathlib import Path
import base64,json,zlib,sys,tempfile
src=Path(tempfile.mkdtemp())
for name,text in json.loads(zlib.decompress(base64.b64decode('{payload}'))).items():
    (src/name).write_text(text,encoding='utf8')
(src/'probe.mp4').write_bytes(base64.b64decode('{probe}'))
sys.path.insert(0,str(src))
"""
    (dest/'job.py').write_text(code+job,encoding='utf8')
    meta=dict(id='legiahung2908/vetra-lavdf-v1-v2',title='Vetra LAVDF V1 V2',code_file='job.py',
              language='python',kernel_type='script',is_private=True,enable_gpu=True,enable_internet=True,
              dataset_sources=['sohailasaberi/lav-df-balanced-subset'],competition_sources=[],kernel_sources=[])
    (dest/'kernel-metadata.json').write_text(json.dumps(meta),encoding='utf8')

if __name__=='__main__':
    build()
