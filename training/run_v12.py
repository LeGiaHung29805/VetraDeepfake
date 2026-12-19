# Executed by the private Kaggle bundle after unpacking sources into src.
import os,subprocess,shutil,time,traceback
from lavdf_dev import prepare
from assets import digest

out=Path('/kaggle/working')
cache=src/'cache'
data=src/'data'
journal=out/'rut_kinh_nghiem.md'
os.environ.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',PYTHONUNBUFFERED='1')
def note(line):
    print(line,flush=True)
    with journal.open('a',encoding='utf8') as f:
        f.write('- '+time.strftime('%Y-%m-%d %H:%M UTC',time.gmtime())+' '+line+'\n')

def run(tool,*args):
    cmd=[sys.executable,str(src/(tool+'.py')),*map(str,args)]
    note('Chạy '+' '.join(cmd[1:]))
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as proc:
        for line in proc.stdout:
            if 'extract' in cmd and line.split()[0:1] and line.split()[0].isdigit():
                if int(line.split()[0])%250 and line.split()[0]!='1':
                    continue
            print(line.rstrip(),flush=True)
        if proc.wait():
            raise RuntimeError(tool+' failed '+str(proc.returncode))
    note('Đã xong '+tool+' '+str(args[-1]))

def read(p):
    return json.loads(p.read_text())

def experiment():
    import torch
    assert torch.cuda.is_available(), 'GPU required'
    note(str((torch.__version__,torch.cuda.get_device_name(),shutil.disk_usage(src).free)))
    meta=next(Path('/kaggle/input').rglob('metadata.json'))
    split=prepare(meta,data)
    assert split['manifest_sha256']=='9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581'
    note(json.dumps(split))
    for f in ['inventory.csv','manifest.csv']:
        shutil.copyfile(data/f,out/f)
    run('assets','--dir',src/'models')
    run('pipeline','analyze','--models',src/'models','--clip',src/'probe.mp4','--out',out/'probe')
    assert read(out/'probe/clip.json')['sha256']==digest(src/'probe.mp4')
    run('pipeline','extract','--models',src/'models','--manifest',data/'manifest.csv','--fps',2,'--batch',8,'--out',cache)
    ix=read(cache/'index.json')
    assert ix['manifest_sha256']==split['manifest_sha256'] and len(ix['items'])==14760
    for f in ['index.json','scores.csv']:
        shutil.copyfile(cache/f,out/f)
    note('Cache dùng chung V1 và V2 '+str(ix['counts']))
    for version in ('V1','V2'):
        dest=out/version
        dest.mkdir()
        weight=1 if version=='V1' else 2
        run('pipeline','fit','--cache',cache,'--negative-weight',weight,'--out',dest/'fusion')
        report=dest/'fusion/fusion_report.json'
        run('evaluate','--cache',cache,'--report',report,'--out',dest/'paired_test.json')
        choice=read(report)['selected']
        point=read(dest/'paired_test.json')['fusion_alerts'][choice]
        note(version+' '+choice+' '+json.dumps(point))
        if not point.get('test',{}).get('meets_fpr_limit'):
            note('Chưa đạt FPR. Giữ ngưỡng đã khóa, không chỉnh theo test.')
        for name in (['M0','M1A','M2A'] if version=='V1' else ['M1A','M2A']):
            model=dest/name
            run('train','--cache',cache,'--model',name,'--epochs',25,'--batch',2,'--accumulate',4,
                '--patience',5,'--seed',44,*(['--balance'] if version=='V2' else []),'--out',model)
            t=read(model/'train_report.json')
            note(version+' '+name+' '+str({k:t.get(k) for k in ['best','ap','macro_f1','positive_weight']}))
            if name!='M0':
                assert digest(model/'best.pt')==t['checkpoint_sha256']
                run('predict','--run',model,'--clip',src/'probe.mp4','--out',model/'probe.json')
        note(version+' hoàn tất. '+('V2 tái dùng cache và M0, chỉ thay trọng số loss.' if version=='V1' else 'So với V1 trên cùng clip trước khi thử cấu hình mới.'))

try:
    experiment()
except Exception as e:
    note('Lỗi '+str(e)+' Kiểm tra đầu ra đã có trước khi chạy lại.')
    traceback.print_exc()
    raise
