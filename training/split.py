"""Build group-disjoint manifest from authorized, independently labelled clips."""
from pathlib import Path
import argparse, csv, hashlib, re, io
import numpy as np
from fusion import PARTS

HEADER="clip_id path source_id person_ids y_v y_a".split()
def build(src,seed):
    with src.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=HEADER:raise ValueError("Expected "+",".join(HEADER))
        rows=list(reader)
    if not rows:raise ValueError("Empty inventory")
    parent=list(range(len(rows)))
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    seen={};ids=set()
    for i,r in enumerate(rows):
        people=r['person_ids'].lower().split('|')
        key=r['source_id'].lower()
        cid=r['clip_id'].lower()
        if any(not re.fullmatch('[a-z0-9_-]{1,70}',v) for v in [cid,key,*people]) or cid in ids:
            raise ValueError(f"Invalid ID or duplicate line {i+2}")
        ids.add(cid)
        if any(r[k] not in ('0','1') for k in ('y_v','y_a')):raise ValueError("Both labels required")
        for identity in ['src_'+key]+['pid_'+v for v in people]:
            parent[find(i)]=find(seen.setdefault(identity,i))
    groups={}
    for i in range(len(rows)):groups.setdefault(find(i),[]).append(i)
    members=sorted(groups.values(),key=lambda ix:min(rows[j]['clip_id'] for j in ix))
    n=len(members)
    if n<4:raise ValueError("Need at least four independent source/person components")
    h=np.zeros((n,4),int)
    for k,indices in enumerate(members):
        for j in indices:h[k,2*int(rows[j]['y_v'])+int(rows[j]['y_a'])]+=1
    ratio=np.array([.6,.15,.10,.15])
    cuts=np.minimum(np.maximum(np.rint(n*ratio.cumsum()[:-1]).astype(int),[1,2,3]),[n-3,n-2,n-1])
    cuts[1]=max(cuts[0]+1,cuts[1])
    cuts[2]=max(cuts[1]+1,cuts[2])
    best=None
    rng=np.random.default_rng(seed)
    for _ in range(512):
        parts=np.split(rng.permutation(n),cuts)
        counts=np.stack([h[p].sum(0) for p in parts])
        if np.any(counts[:,0]==0) or np.any(counts[:,[1,3]].sum(1)==0) or np.any(counts[:,[2,3]].sum(1)==0):continue
        score=np.sum((counts/np.maximum(h.sum(0),1)-ratio[:,None])**2)
        if best is None or score<best[0]:best=(score,parts,counts)
    if best is None:raise ValueError("No valid grouped split found. Check labels or add independent groups.")
    buf=io.StringIO(newline='')
    writer=csv.writer(buf)
    writer.writerow("clip_id path group_id split y_v y_a".split())
    for part,p,c in zip(PARTS,best[1],best[2]):
        print(part,len(p),"groups V0A0 V0A1 V1A0 V1A1",c.tolist())
        for k in p:
            g=hashlib.sha256('|'.join(sorted(rows[j]['clip_id'] for j in members[k])).encode()).hexdigest()[:20]
            for j in members[k]:
                r=rows[j]
                writer.writerow([r['clip_id'],r['path'],g,part,r['y_v'],r['y_a']])
    return buf.getvalue()

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--inventory',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--seed',type=int,default=44)
    args=cli.parse_args()
    if args.inventory.resolve().parent!=args.out.resolve().parent:raise ValueError('Place output next to inventory')
    content=build(args.inventory,args.seed)
    with args.out.open('x',encoding='utf8',newline='') as f:f.write(content)

