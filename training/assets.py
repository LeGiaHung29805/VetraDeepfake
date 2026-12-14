"""Fetch immutable upstream definitions and pretrained weights. No installation."""
from pathlib import Path
from hashlib import sha256
import argparse, urllib.request, tempfile, shutil, types, json

DB = "https://raw.githubusercontent.com/SCLBD/DeepfakeBench/f188b1c105465e2e5377eb536a95022ae0e4522d/"
AA = "https://raw.githubusercontent.com/clovaai/aasist/a04c9863f63d44471dde8a6abcb3b082b07cd1d1/"
ASSETS = {
    "vision.py":(DB+"training/networks/xception.py","282eb312a3544a2740a481b5ec1b68b525bc75570f9dbf42be464e65fa49dfd7"),
    "xception_best.pth":("https://github.com/SCLBD/DeepfakeBench/releases/download/v1.0.1/xception_best.pth","dd61186f9ac8e99aae85982cae338b555dfaeef042f6b699e5a55cae3998ba47"),
    "audio.py":(AA+"models/AASIST.py","9e0d3e80937dd0577beea7883098465a479da23a198ebc0d712abcc59b0bec50"),
    "AASIST-L.conf":(AA+"config/AASIST-L.conf","9e2e2610b2260b421bf2083646dde4747a6a5cdd138015066d83bc61b6b214cf"),
    "AASIST-L.pth":(AA+"models/weights/AASIST-L.pth","814331d088032bb4c3fa61cc014789eadeed464209dd094ab3a2dd6ffbdce27a")
}
def digest(p):
    h=sha256()
    with Path(p).open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()

def verify(root,key):
    p=Path(root)/key
    if not p.is_file() or digest(p)!=ASSETS[key][1]:
        raise ValueError(f"Missing or mismatched file: {p}. Check assets.py and upstream release.")
    return p

def fetch(root):
    root.mkdir(parents=True,exist_ok=True)
    for key,(url,expected) in ASSETS.items():
        p=root/key
        if not p.exists():
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                q=Path(tmp)/key
                with urllib.request.urlopen(url,timeout=240) as resp, q.open("wb") as out:
                    shutil.copyfileobj(resp,out)
                if digest(q)!=expected:raise ValueError(f"Download checksum mismatch for {key}")
                q.replace(p)
        print("OK",verify(root,key))

def network(root,visual):
    import torch
    code=verify(root,"vision.py" if visual else "audio.py").read_text(encoding="utf8")
    # Detach only the benchmark's registry decorator. Execute the digest-pinned module.
    if visual:
        code=code.replace("from metrics.registry import BACKBONE","").replace('@BACKBONE.register_module(module_name="xception")','')
    mod=types.ModuleType("eng03_external")
    exec(compile(code,"pinned_model","exec"),mod.__dict__)
    if visual:
        model=mod.Xception(dict(num_classes=2,mode="original",inc=3,dropout=False))
    else:
        model=mod.Model(json.loads(verify(root,"AASIST-L.conf").read_text())["model_config"])
    sd=torch.load(verify(root,"xception_best.pth" if visual else "AASIST-L.pth"),map_location="cpu",weights_only=True)
    if visual:sd={k.removeprefix("backbone."):v for k,v in sd.items()}
    model.load_state_dict(sd,strict=True)
    return model.eval().requires_grad_(False)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--dir",type=Path,default=Path("models"))
    fetch(p.parse_args().dir)
