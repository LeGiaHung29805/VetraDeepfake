"""Build the seven private RGB jobs. Does not submit to Kaggle."""

import base64
import json
import re
import zlib

from package_ap import build
from package_cache import ROOT, USER

PLAN = {
    "eb4": ("E-B", 0.0001),
    "rb4": ("R-B", 0.0001),
    "xa4": ("X-A", 0.0001),
    "ea4": ("E-A", 0.0001),
    "ra4": ("R-A", 0.0001),
    "eb3": ("E-B", 0.001),
    "rb3": ("R-B", 0.001),
}


def package_one(key):
    trial, lr = PLAN[key]
    tag = "lr44-" + key
    folder = build(tag, trial, seed=44, lr=lr, seconds=41600)
    meta = json.loads((folder / "kernel-metadata.json").read_bytes())
    if not (
        meta["id"] == USER + "/vetra-ap-" + tag
        and meta["is_private"]
        and meta["enable_gpu"]
        and meta["enable_internet"] == trial.endswith("-B")
        and meta["kernel_sources"]
        == [USER + "/vetra-cache-2fps-" + str(i) for i in range(3)]
        and not meta["dataset_sources"]
        and not meta["competition_sources"]
    ):
        raise ValueError("Wrong sources or privacy settings")
    script = (folder / "job.py").read_text(encoding="utf8")
    compile(script, "job", "exec")
    encoded = re.findall(r"b64decode\('([^']+)'", script)
    packed = json.loads(zlib.decompress(base64.b64decode(encoded[0])))
    if not all(v == (ROOT / n).read_text(encoding="utf8") for n, v in packed.items()):
        raise ValueError("Training code changed")
    if trial == "X-A":
        from assets import verify
        from m1_arch import SOURCE

        if base64.b64decode(encoded[1]) != verify(SOURCE, "vision.py").read_bytes():
            raise ValueError("Xception source changed")
    return folder


if __name__ == "__main__":
    for k in PLAN:
        print(package_one(k))
