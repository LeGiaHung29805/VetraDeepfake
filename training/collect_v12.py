"""Collect one private Kaggle run and record each result once, without resubmitting."""
import argparse, hashlib, json, time
from pathlib import Path
from kaggle import api
from requests.exceptions import RequestException

ROOT=Path(__file__).resolve().parents[1]
JOB='legiahung2908/vetra-lavdf-v1-v2'
EXPECTED='9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def record(folder, title, body):
    file=ROOT/'docs'/folder/'README.md'
    if title not in file.read_text(encoding='utf8'):
        with file.open('a',encoding='utf8') as f:
            f.write('\n## '+title+'\n\n'+body+'\n')

def collect(dest, run):
    if sha(dest/'manifest.csv')!=EXPECTED:
        raise ValueError('Unexpected manifest')
    ix=read(dest/'index.json')
    assert ix['manifest_sha256']==EXPECTED and ix['scores_sha256']==sha(dest/'scores.csv')
    summary=[]
    for v in ['V1','V2']:
        p=dest/v
        r=read(p/'fusion/fusion_report.json')
        e=read(p/'paired_test.json')
        assert not (r['synthetic'] or e['synthetic'])
        assert r['input_sha256']==e['input_sha256']==ix['scores_sha256']
        assert r['pipeline_id']==ix['pipeline_id'] and r['manifest_sha256']==EXPECTED
        name=r['selected']
        point=e['fusion_alerts'][name]
        t=point.get('test')
        line=f"{v} · {name} · macro-F1 đối chứng {r['models'][name]['macro_f1']:.4f}. "
        if t:
            line+=f"Ngưỡng {point['threshold']:.8g}, FPR {t['fp']}/{t['fp']+t['tn']} ({t['fpr']:.3%}), Recall {t['recall']:.3%}, FDR {t['fdr'] if t['fdr'] is not None else 'N/A'}. "
            line+=('Đạt giới hạn FPR.' if t['meets_fpr_limit'] else 'Vượt 2%. Kiểm tra lỗi V0A0 trên validation trước vòng mới.')
        else:
            line+='Không tìm được ngưỡng có Recall dương với FPR ≤ 2%. Rà lại phân bố điểm validation.'
        for model in ['M1A','M2A']:
            m=p/model
            report=read(m/'train_report.json')
            assert report['manifest_sha256']==EXPECTED and sha(m/'best.pt')==report['checkpoint_sha256']
            line+=f" {model} AP validation {report['best']['val_ap']:.4f}, probe {read(m/'probe.json')['status']}."
        summary.append(line)
        record('rut_kinh_nghiem',run+' · '+v,line+' Giữ lại checkpoint, scores.csv và báo cáo. Không fit lại khi chỉ cần đối chiếu.')
    record('next_turn',run+' · đã tải và kiểm digest','\n\n'.join(summary)+'\n\nĐầu ra cục bộ tại '+str(dest.relative_to(ROOT))+'. Đối chiếu coverage trước khi chọn bước tiếp.')
    print(*summary,sep='\n')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('version',type=int)
    parser.add_argument('--wait',action='store_true')
    args=parser.parse_args()
    job=JOB+'/'+str(args.version)
    run='Kaggle '+job
    dest=ROOT/'artifacts'/('vetra-result-'+str(args.version))
    dest.mkdir(exist_ok=True)
    while True:
        try:
            response=api.kernels_status(job)
            if response.status.name.upper()=='COMPLETE':
                api.kernels_output(job,str(dest))
        except RequestException as error:
            if not args.wait or (error.response is not None and error.response.status_code in (401,403)):
                raise
            print('Network retry',type(error).__name__,flush=True)
            time.sleep(180)
            continue
        state=response.status.name.upper()
        print(state,flush=True)
        if state=='COMPLETE':
            collect(dest,run)
            return
        if state not in ('RUNNING','QUEUED','PENDING'):
            (dest/'failure.log').write_text(api.kernels_logs(job),encoding='utf8')
            record('rut_kinh_nghiem',run+' · '+state,'Xem '+str(dest.relative_to(ROOT))+'/failure.log trước khi chạy lại. Kiểm tra bước cuối và đầu ra còn dùng được.')
            return
        if not args.wait:
            return
        time.sleep(180)

if __name__=='__main__':
    main()
