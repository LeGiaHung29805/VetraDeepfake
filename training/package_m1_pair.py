"""Package one private matched training experiment. Does not submit it."""
import argparse
import json
import re
from package_cache import package, USER, ROOT


def build(tag, arch="E", phase="pilot", seed=44, rate=None, legacy=False):
    if phase != "pilot":
        raise ValueError("Use package_ap.py for LR selection and confirmation")
    if not re.fullmatch("[a-z0-9-]{1,32}", tag) or arch not in ("E", "R"):
        raise ValueError("Invalid tag or backbone")
    if rate is not None or seed != 44:
        raise ValueError("Invalid pilot or screening protocol")
    slug = "vetra-m1-" + tag
    if (ROOT.parent/"artifacts"/slug).exists():
        raise FileExistsError("Choose a fresh run name")
    sources = [f"{USER}/vetra-cache-2fps-{i}" for i in range(3)]
    if legacy:
        sources.append(USER+"/vetra-cached-m1b-imagenet01")
    entry = f"""from m1_pair import run
run(Path('/kaggle/input'),src/'stage',Path('/kaggle/working/M1'),
    {arch!r},{phase!r},{seed!r},{rate!r},{legacy!r})
"""
    dest = package(slug, "assets cache_parts evaluate fusion lavdf_dev media pipeline train "
                   "m1a_cache m1a_screen m1_pair", entry, sources)
    path = dest/"kernel-metadata.json"
    meta = json.loads(path.read_text())
    meta["enable_internet"] = True  # Only the pinned ImageNet weights are fetched.
    path.write_text(json.dumps(meta, indent=2), encoding="utf8")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tag")
    parser.add_argument("--arch", choices=["E","R"], default="E")
    parser.add_argument("--phase", choices=["pilot"], default="pilot")
    parser.add_argument("--seed", type=int, default=44)
    parser.add_argument("--rate", type=float)
    parser.add_argument("--legacy", action="store_true", help="Re-score imagenet01 on validation")
    print(build(**vars(parser.parse_args())))
