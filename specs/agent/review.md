# Biên bản rà tài liệu Vee · các module 001–007

20/12/2026 · [Hồ sơ duyệt](README.md) · [Đo lường](metrics.md) · [Nguồn](sources.md) · Nền `574729c`

**Kết luận** · Có thể trình duyệt thiết kế. Chưa đủ bằng chứng cho phát hành hoặc kết luận hiệu quả. Không có số đo trên người dùng, video thật hay tập độc lập.

## Kiểm tra đã thực hiện

| Phạm vi | Bằng chứng tài liệu | Chưa được chứng minh |
|---|---|---|
| Cấu trúc | 7/7 mốc có đủ spec, kế hoạch, mô hình, hợp đồng, nghiên cứu, ca kiểm, checklist và công việc. Spec Kit nhận đủ các mốc. | Chất lượng triển khai |
| Hình dạng | 14/14 schema hợp lệ Draft 2020-12, 237 dòng mẫu hợp lệ. 28/28 biến thể sai bị từ chối, gồm một vi phạm nghiệp vụ và một trường lạ trên mỗi bộ. | Độ đúng của nhãn ngôn ngữ |
| Quan hệ | Kiểm trùng ID, tham chiếu nguồn, thứ tự, cha câu, biến mẫu, đường dự phòng, nhãn minh họa và số đo trống. | Quyền phát hành và độ tin cậy của nguồn trong từng phiên |
| Chính sách | Đối chiếu 512 tổ hợp Boolean trên 9 đầu vào của bảng với biểu thức bốn hành động. Gồm cả tổ hợp không thể xảy ra ở dữ liệu thật. | Mức báo nhầm, bỏ sót ngoài thực tế và lựa chọn ngưỡng tốt nhất |
| Chuỗi dựng | 7 ảnh chụp AG05 thống nhất. 48/48 ca khớp kỳ vọng từ mã đã cho. Đi qua 14/14 luật, 8/8 ý hỏi và 6/6 thẻ ứng viên, K04 không trả về. | Bộ trích từ video, kiểm quyền thật, HINT, thu hồi trực tuyến, giao dịch đồng thời, 16 ca AG tích hợp |
| Đo lường | 7 phiếu chính ở NOT_RUN, không có điểm giả. | Tính đại diện, độ lệch giữa nhóm, cỡ mẫu, kết quả mù hoặc kết luận nhân quả |

**Mã đối chiếu SHA-256** của danh sách 28 tệp JSON được chuẩn hóa xuống dòng LF là `a2be6b77fc58a700e12069a480ff8184bf65c0e6e4a3eb90fc5d9bfad62f0637`. Mã chỉ nhận diện dữ liệu và schema ở bản soạn này. Mọi thay đổi cần kiểm lại. Mã bản kê lượt đo sẽ khác vì bao gồm cấu hình và đầu ra.

## Phạm vi kiểm bổ sung 0.2

Kiểm 12 quan sát, 5 lần phát câu, nhóm đã gán sẵn trong 5 hồ sơ có DIRECT và đối chiếu R_SPLIT với R_SAME. [X01–X12](acceptance.md) là kịch bản nghiệm thu đề xuất. Chưa chạy chúng qua hệ thống. Đoạn kiểm bên dưới không tự nhận dạng vai, câu hoặc quan hệ từ tiếng Việt.

## Phát hiện đã xử lý

1. Mẫu mã nguồn cũ không nhận A11Y01 và A11Y02. Sửa ràng buộc và kiểm tham chiếu về đúng sổ.
2. Một số ví dụ vô can và chỉ có SYNC trước đây trả NO_MATCH. Đã sửa thành INSUFFICIENT khi thiếu nội dung đủ điều kiện theo [policy hiện tại](../../backend/app/decision_policy/rules.py). Câu Q06 vẫn có thể hợp lệ.
3. Bộ ban đầu thiếu nhánh phụ thuộc và vài hàng luật. Bổ sung 16 ca để có 8 ca mỗi nhóm. Cân số ca theo nhóm không bảo đảm cân lớp, cân sắc thái vùng miền hay tính đại diện. Còn thiếu tiếng ồn ASR/OCR đời thực, nhiều chủ thể và bộ kín.
4. Dừng ngay khi PAUSE trong phiên mới khác [kiểm thử A07 cũ](../../backend/tests/test_verification_history.py). Cần duyệt cách giữ hai phiên bản. K05 thủ công chỉ gợi ý. Mở rộng nhận diện ADVANCE_FEE_REQUIRED từ từ điển được tách thành điều kiện riêng ở [005](005-agent-knowledge-base/data-model.md).

## Phân bổ công việc sau duyệt

| Mốc | Tổng | US1 | US2 | US3 | US4 | US5 | Chuẩn bị, nền và hồi quy | Tiêu chí theo từng US |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| [001](001-agent-orchestration/tasks.md) | 24 | 4 | 4 | 3 | 3 | 2 | 8 | [AG01–AG16 và US5](001-agent-orchestration/quickstart.md) |
| [002](002-agent-data-foundation/tasks.md) | 14 | 2 | 2 | 2 | 2 | — | 6 | [SC-01–05](002-agent-data-foundation/quickstart.md) |
| [003](003-agent-rule-base/tasks.md) | 14 | 2 | 2 | 2 | 2 | — | 6 | [SC-01–05](003-agent-rule-base/quickstart.md) |
| [004](004-agent-question-bank/tasks.md) | 14 | 2 | 2 | 2 | 2 | — | 6 | [SC-01–05](004-agent-question-bank/quickstart.md) |
| [005](005-agent-knowledge-base/tasks.md) | 14 | 2 | 2 | 2 | 2 | — | 6 | [SC-01–05](005-agent-knowledge-base/quickstart.md) |
| [006](006-agent-response-templates/tasks.md) | 14 | 2 | 2 | 2 | 2 | — | 6 | [SC-01–05](006-agent-response-templates/quickstart.md) |
| [007](007-agent-evaluation/tasks.md) | 14 | 2 | 2 | 2 | 2 | — | 6 | [SC-01–05](007-agent-evaluation/quickstart.md) |
| **Tổng** | **108** | **16** | **16** | **15** | **15** | **2** | **44** | Chưa đánh dấu triển khai |

Mỗi mốc mới có một ca thử và một phần xử lý cho từng US. Sau khi khóa đầu vào có thể chuẩn bị T004, T006 và T008 song song ở các tệp riêng. Với 001, ưu tiên US1–US2, US5 và hồi quy T020–T022. Định nghĩa đánh giá trước, ghép bộ mã, luật, câu và mẫu nền trước khi mở tri thức. Kiểm checklist công việc theo ID, nhãn US, đường dẫn, liên kết trường và trạng thái mở.

## Tái kiểm cấu trúc

Chạy từ gốc repository của nhánh tài liệu với PowerShell. Không lưu lựa chọn mốc vào cấu hình cá nhân.

```powershell
& {
    $prior = $env:SPECIFY_FEATURE_DIRECTORY
    $persist = $env:SPECIFY_FEATURE_NO_PERSIST
    try {
        $env:SPECIFY_FEATURE_NO_PERSIST = '1'
        foreach ($dir in Get-ChildItem -Directory 'specs/agent/00*-agent-*') {
            $env:SPECIFY_FEATURE_DIRECTORY = "specs/agent/$($dir.Name)"
            ./.specify/scripts/powershell/check-prerequisites.ps1 -RequireSpec -RequireTasks -IncludeTasks -Json
        }
    } finally {
        $env:SPECIFY_FEATURE_DIRECTORY = $prior
        $env:SPECIFY_FEATURE_NO_PERSIST = $persist
    }
}
```

<details>
<summary>Phụ lục kiểm JSON và đối chiếu ca dựng bằng Python</summary>

Dùng Python 3.11 trở lên có `jsonschema` hỗ trợ Draft 2020-12, tại gốc repository. Đoạn kiểm chỉ đọc tài liệu cục bộ. Không nhập mã backend, kết nối dịch vụ hoặc dùng nhãn mẫu để tính hiệu quả sản phẩm. Kiểm từng bước trước và sau câu trả lời dựng, giả lập quyền R2 và so với kỳ vọng đã ghi riêng.

```python
from pathlib import Path
from collections import Counter
from copy import deepcopy
from datetime import date
import hashlib
import itertools
import json
import re

from jsonschema import Draft202012Validator

if not __debug__:
    raise RuntimeError('Run without -O')

root = Path('specs/agent')
files = sorted(root.glob('*/samples/*.json'))
data, index, hashes = {}, {}, []


def reject_duplicate(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)


def read(f):
    return json.loads(f.read_text('utf-8'), object_pairs_hook=reject_duplicate)
invalid = {'observations':('event_code','SYNC'), 'issuances':('ordinal',4),
           'intake':('can_publish',True), 'labels':('independent_review',True), 'session':('asked_count', 4), 'events':('origin', 'UNKNOWN'), 'lexicon':('label', 'YES'),
           'rules':('all',[]), 'questions':('intent', 'SYNC'), 'cards':('state', 'PUBLISHED'),
           'sources':('approved',True), 'templates':('slots',['raw_chat']),
           'cases':('split', 'LOCKED_TEST'), 'scorecard':('value', 0)}

for f in files:
    k = f.stem
    sf = f.parents[1]/'contracts'/f'{k}.schema.json'
    a = read(f)
    s = read(sf)
    Draft202012Validator.check_schema(s)
    v = Draft202012Validator(s)
    v.validate(a)
    assert a['kind']==k and a['scope']=='DRAFT_ONLY'
    b = deepcopy(a)
    key, value = invalid[k]
    b['items'][0][key] = value
    assert not v.is_valid(b), k
    b = deepcopy(a)
    b['items'][0]['unexpected']=1
    assert not v.is_valid(b), k
    assert k not in data
    data[k] = a['items']
    index[k] = {x['id']:x for x in data[k]}
    assert len(index[k])==len(data[k])
    for path in [f, sf]:
        hashes.append((path.relative_to(root).as_posix(), hashlib.sha256(path.read_text(encoding='utf-8').encode()).hexdigest()))
assert set(invalid)==set(data)
print('Schema, samples, invalid mutations', len(files), sum(map(len, data.values())), len(files)*2)

for name, rows in data.items():
    for row in rows:
        assert set(row.get('sources',[]))<=index['sources'].keys(), row['id']
for r in data['sources']:
    date.fromisoformat(r['checked_on'])
    assert r['url'] in (root/'sources.md').read_text('utf8')
for k in ['questions', 'rules']:
    assert [r['rank'] for r in data[k]]==list(range(1, len(data[k])+1))
q = index['questions']
by_intent = {r['intent']:r for r in q.values()}
assert len(q)==len(by_intent)
for x in q.values():
    assert x['intent'] in index['events']
    if x['parent_yes']:
        assert by_intent[x['parent_yes']]['rank'] < x['rank']
    assert x['answers']==dict(YES='YES',NO='NO',UNKNOWN='UNKNOWN',SKIP=None)
for e in data['events']:
    rows = [x for x in data['lexicon'] if x['focus']==e['id']]
    if e['id']=='SYNC':
        assert not rows
        continue
    assert Counter(x['label'] for x in rows)==Counter(DIRECT=2,NEGATED=1,QUOTED=1,UNCERTAIN=1,ABSENT=1)
    if e['origin']=='SELF_ONLY':
        assert all(x['source']=='SELF_REPORT' for x in rows)
for x in data['cards']:
    assert x['question'] is None or x['question'] in q
    assert set(x['requires'])<=index['events'].keys()
    assert x['positive']!=x['negative']
for t in data['templates']:
    assert sorted(re.findall(r'\{(\w+)\}', t['text']))==sorted(t['slots'])
    fb = t['fallback']
    if t['action']=='*':
        assert fb=='OMIT'
    elif fb:
        assert index['templates'][fb]['action']==t['action'] and not index['templates'][fb]['fallback']
    else:
        assert t['id']=='BASE_'+t['action']
assert len(set(r['metric'] for r in data['scorecard']))==7
assert all(r['status']=='NOT_RUN' for r in data['scorecard'])
for x in data['labels']:
    c = index['cases'][x['case_id']]['expected']
    before = x['step']=='INITIAL'
    assert x['action']==c['initial' if before else 'after']
    chosen = c['question' if before else 'next']
    assert (chosen in x['acceptable'] if chosen else not x['acceptable'])
    assert set(x['acceptable'])<=index['questions'].keys()
    if not before or not c['reply']:
        assert x['card']==c['eligible_card']
assert len(set((t['case_id'], t['step']) for t in data['labels']))==len(data['labels'])
print('IDs, sources, graph, slots and scores OK')

rules = data['rules']


def choose(s):
    return next(r for r in rules if set(r['all'])<=s)


def table(s):
    if 'AUTH' in s or ('PAY' in s and 'MISMATCH' in s) or ('PRESS' in s and {'PAY', 'APP', 'ADVANCE_FEE_REQUIRED'} & s):
        return 'PAUSE'
    if {'PAY', 'PRESS', 'APP', 'ADVANCE_FEE_REQUIRED', 'MISMATCH', 'UNVERIFIED_ORIGIN', 'CONFLICT'} & s:
        return 'VERIFY'
    return 'INSUFFICIENT' if 'NO_CONTENT' in s else 'NO_MATCH'
bits = sorted(set().union(*(r['all'] for r in rules)))
for mask in itertools.product([0, 1], repeat = len(bits)):
    s = {b for b, m in zip(bits, mask) if m}
    assert choose(s)['action']==table(s)
print('Rule truth table', 2**len(bits))

steps = data['session']
assert [s['version'] for s in steps]==list(range(7))
assert [s['revision'] for s in steps]==[1, 1, 2, 2, 3, 4, 4]
assert [s['question'] for s in steps]==['Q03', 'Q03']+[None]*5
assert [s['finalized'] for s in steps]==[False]*3+[True,False,False,True]
assert [s['pending'] for s in steps]==[False,True]+[False]*5
assert len(set(s['technical_ref'] for s in steps))==1
for s in steps:
    assert s['asked_count']==1 and s['explain_used']==0
    assert s['action']==choose(set(s['observed']+s['yes']))['action']
print('Session snapshots OK', len(steps))

rids, qids, cids = set(), set(), set()
for c in data['cases']:
    flags = set(c['flags'])
    d = set(c['observed'])-{'SYNC'}
    y = set(c['yes'])
    assert not y.intersection(c['unknown'])
    assert all(index['events'][x]['origin']!='SELF_ONLY' for x in c['observed'])
    neg = {x[8:] for x in flags if x.startswith('NEGATED_')}
    no = {'AUTH'} if c['id']=='REVIEW_1' else set()
    assert bool((d&no)|(neg&y)|(neg&d))==('CONFLICT' in flags)
    known = d|neg|y|no|set(c['unknown'])
    expected = c['expected']
    def signals():
        pos = d|y
        s = pos|(flags&{'CONFLICT'})
        if not (pos|neg|no)-{'DUBBED'} and not any(x.startswith('QUOTED_') for x in flags):
            s.add('NO_CONTENT')
        return s
    assert ('NO_CONTENT' in signals())==('NO_CONTENT' in flags), c['id']
    def scan():
        rule = choose(signals())
        rids.add(rule['id'])
        action = rule['action']
        available = signals()|flags|set(c['observed'])
        if action!='PAUSE' and not {'STOPPED', 'BUDGET_FULL'} & flags:
            for r in data['questions']:
                if r['intent'] in known or (r['parent_yes'] and r['parent_yes'] not in y):
                    continue
                if set(r['any'])&available and set(r['all'])<=available:
                    qids.add(r['id'])
                    return action, r['id']
        return action,None
    action, asked = scan()
    assert [action, asked]==[expected['initial'], expected['question']],(c['id'], action, asked)
    if asked:
        code = q[asked]['intent']
        known.add(code)
        if expected['reply']=='YES':
            y.add(code)
        if expected['reply']=='NO':
            no.add(code)
    after, nxt = scan()
    assert [after, nxt]==[expected['after'], expected['next']],(c['id'], after, nxt)
    pos = set(c['observed'])|y
    eligible = [k for k in data['cards'] if k['fixture_role']=='CANDIDATE' and after in k['actions']
              and not set(k['blocks'])&flags and set(k['requires'])<=pos and not set(k['requires'])&(no|neg)]
    eligible.sort(key=lambda k:(k['id']!='K06',-len(k['requires']), k['id']))
    card = eligible[0]['id'] if eligible else None
    if card:
        cids.add(card)
    assert card==expected['eligible_card'],(c['id'], card)
print('Cases',Counter(r['group'] for r in data['cases']))
print('Coverage', len(rids), len(qids), len(cids), 'missing', set(index['rules'])-rids, set(q)-qids, set(index['cards'])-cids)
assert len(rids)==14 and len(qids)==8 and set(index['cards'])-cids=={'K04'}
# Static checks for a subset of the new scenarios, on prelinked synthetic inputs.
groups = {}
for item in data['observations']:
    assert item['event_code'] in index['events']
    assert index['events'][item['event_code']]['origin'] != 'SELF_ONLY'
    if item['segment_ref']:
        assert 0 <= item['start_ms'] < item['end_ms']
    else:
        assert item['start_ms'] is None and item['end_ms'] is None
        assert item['polarity'] != 'DIRECT'
    if item['polarity']=='DIRECT':
        assert item['quality_flag']=='CLEAR' and item['scope_ref']
        groups.setdefault(item['request_id'],{}).setdefault(item['scope_ref'],set()).add(item['event_code'])
assert set(groups)=={'R_SPLIT','R_SAME','R_AI','R_FEE','R_OTP'}
for rid, winner in [('R_SPLIT','R06'),('R_SAME','R02'),('R_AI','R14'),('R_FEE','R07'),('R_OTP','R01')]:
    scopes = list(groups[rid].values())
    assert min(map(choose,scopes), key=lambda r:r['rank'])['id']==winner
    if rid in {'R_SPLIT','R_SAME'}:
        assert choose(set.union(*scopes))['id']=='R02'
        assert any({'PAY','PRESS'}<=s for s in scopes)==(rid=='R_SAME')
seen, opened = {}, set()
for item in data['issuances']:
    sid = item['session_id']
    question = q[item['question_id']]
    assert question['intent']==item['intent']
    assert item['question_text_snapshot'] in (question['prompt'],question['alternate'])
    assert item['reason_code'] in question['any'] + question['all']
    used = seen.setdefault(sid,set())
    assert sid not in opened and item['intent'] not in used
    used.add(item['intent'])
    assert item['ordinal']==len(used)<=3
    if item['closed_version'] is None:
        opened.add(sid)
    else:
        assert item['closed_version']>item['issued_version']
    assert (item['close_reason']=='ANSWERED') == (item['answer'] is not None)
    if item['request_id'] in groups:
        assert item['reason_code'] in groups[item['request_id']][item['scope_ref']]
print('Scoped inputs and issue records OK',len(data['observations']),len(data['issuances']))
print('Manifest', hashlib.sha256(json.dumps(sorted(hashes), separators=(',', ':')).encode()).hexdigest())
```

</details>
