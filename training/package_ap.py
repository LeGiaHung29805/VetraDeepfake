"""Build a private single-channel Kaggle job. No upload or submission."""
import argparse
import json
import re
from package_cache import ROOT, USER, package
from train_ap import configuration, TRIALS


def build(tag,trial,seed=44,lr=None,resume=None,seconds=10200):
    config = configuration(trial,seed,lr)
    slug = "vetra-ap-"+tag
    if not re.fullmatch("[a-z0-9-]{1,32}",tag) or (ROOT.parent/"artifacts"/slug).exists():
        raise ValueError("Use a fresh tag")
    if not 900 <= seconds <= 42000:
        raise ValueError("Invalid job budget")
    sources = [f"{USER}/vetra-cache-2fps-{i}" for i in range(3)]
    if resume:
        if not re.fullmatch(r"vetra-ap-[a-z0-9-]{1,32}",resume) or resume==slug:
            raise ValueError("Choose a prior private job slug")
        sources.append(USER+"/"+resume)
    entry=f"""from train_ap import main
root=Path('/kaggle/input')
previous=None
if {bool(resume)}:
    paths=list(root.rglob('latest.pt'))
    if len(paths)!=1: raise ValueError("Prior state missing or ambiguous")
    previous=paths[0].parent
main(root,src/'stage',Path('/kaggle/working/ap'),{trial!r},{seed!r},{lr!r},
     device='cuda',resume=previous,seconds={seconds!r})
"""
    if trial=="X-A":
        from assets import verify
        from m1_arch import SOURCE
        import base64
        encoded=base64.b64encode(verify(SOURCE,"vision.py").read_bytes()).decode()
        entry=f"""from m1_arch import SOURCE
SOURCE.mkdir(parents=True,exist_ok=True)
(SOURCE/'vision.py').write_bytes(base64.b64decode('{encoded}'))
"""+entry
    dest=package(slug,"assets cache_parts cache_reader evaluate fusion lavdf_dev media pipeline train "
                  "m1a_cache m1a_screen m1_pair m1_recipes early_stopping m1_arch train_ap",entry,sources)
    if config["model"]=="M1B" and not resume:
        meta=dest/"kernel-metadata.json"
        obj=json.loads(meta.read_bytes())
        obj["enable_internet"]=True
        meta.write_text(json.dumps(obj),encoding="utf8")
    return dest


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("tag")
    p.add_argument("trial",choices=TRIALS)
    p.add_argument("--seed",type=int,default=44)
    p.add_argument("--lr",type=float)
    p.add_argument("--seconds",type=int,default=10200)
    p.add_argument("--resume",help="Prior vetra-ap-* kernel slug without user name")
    print(build(**vars(p.parse_args())))
