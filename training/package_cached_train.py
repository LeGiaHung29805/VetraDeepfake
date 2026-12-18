"""Prepare a private GPU job from existing CPU outputs. No submission here."""
import argparse, json
from package_cache import package, USER

def build(model,tag,balanced=False,screen=None,confirm_seed=None):
    sources=[USER+'/vetra-cache-2fps-'+str(i) for i in range(3)]
    if confirm_seed is not None and (not screen or confirm_seed not in (44,45,46)):
        raise ValueError('Confirmation requires --screen and a prespecified seed')
    if screen:
        if model != 'M1A' or balanced or len(screen) != len(set(screen)):
            raise ValueError('Screening requires unique M1A trials without --balance')
        epochs = 5 if confirm_seed is None else 25
        seed = 44 if confirm_seed is None else confirm_seed
        entry=f"""import subprocess
cmd=[sys.executable,'-u',str(src/'train.py'),'--model','M1A','--screen',*{screen!r},
     '--cache','/kaggle/input','--stage',str(src/'stage'),'--device','cuda',
     '--epochs','{epochs}','--patience','5','--seed','{seed}','--batch','2','--accumulate','4',
     '--out','/kaggle/working/M1A']
subprocess.run(cmd,check=True)
"""
        return package('vetra-m1a-'+tag,
            'assets cache_parts evaluate fusion lavdf_dev media pipeline train m1a_cache m1a_screen',
            entry,sources)
    entry=f"""import subprocess,time
out=Path('/kaggle/working')
cmd=[sys.executable,str(src/'train.py'),'--cache','/kaggle/input','--stage',str(src/'stage'),
     '--model','{model}','--batch','8','--accumulate','1','--device','cuda',
     '--epochs','25','--patience','5','--seed','44','--out',str(out/'{model}')]
if {balanced}:cmd.append('--balance')
if '{model}'=='M1B':
    cmd[cmd.index('--epochs')+1]='10'
    cmd.extend(['--tune','5','--visual-alerts'])
    from train import make_model
    print('Checking ImageNet weights',flush=True)
    del_model=make_model('M1B')
    del del_model
    print('Starting M1B from private cache',flush=True)
started=time.monotonic()
subprocess.run([cmd[0],'-u',*cmd[1:]],check=True)
report=json.loads((out/'{model}'/'train_report.json').read_text())
(out/'rut_kinh_nghiem.md').write_text('Cached run {tag} · {model} · '+str(round(time.monotonic()-started))+' s. Manifest '+report['manifest_sha256']+' · best '+str(report.get('best'))+' · AP '+str(report['ap'])+' · batch 8 x 1. Compare validation AP with the previous run before reuse.')
"""
    dest=package('vetra-cached-'+model.lower()+'-'+tag,
                 'assets cache_parts cache_reader evaluate fusion lavdf_dev media pipeline train',entry,sources)
    if model=='M1B':
        path=dest/'kernel-metadata.json'
        meta=json.loads(path.read_text())
        meta['enable_internet']=True  # torchvision ImageNet weights
        path.write_text(json.dumps(meta))
    return dest

if __name__=='__main__':
    import re
    p=argparse.ArgumentParser()
    p.add_argument('model',choices=['M0','M1A','M1B','M2A'])
    p.add_argument('tag')
    p.add_argument('--balance',action='store_true')
    p.add_argument('--screen',nargs='+',choices=['E01','E02','E03','E03-W','E04'])
    p.add_argument('--confirm-seed',type=int,choices=[44,45,46],
                   help='Run up to 25 epochs on train/validation only, patience 5')
    args=p.parse_args()
    if not re.fullmatch('[a-z0-9-]{1,32}',args.tag):
        p.error('Use a slug as tag')
    print(build(args.model,args.tag,args.balance,args.screen,args.confirm_seed))
