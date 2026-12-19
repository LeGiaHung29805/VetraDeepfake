"""Read only training and validation crops from the pinned LAV-DF RGB cache."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import shutil
import zlib

import numpy as np

from assets import digest
from cache_parts import MANIFEST, FPS, media_hash
from media import fingerprint

# SHA-256 of the three private version-1 indexes verified against the dev44 manifest.
INDEX_HASHES = (
    "00ca7c5bafc526df4e88f7d5a7569ae0c480f2a80ff2a5f8e540a728e6e7e064",
    "2ca2c5e6c42fe2c3cb210be9f1839c770080416c61fb7977c89da80f56c201dd",
    "3aa195ce668cd88797d9b34e0e443ab8d88f9557a3a16a39c499178486e1b761",
)
SPLITS = ("train", "validation")
FRAME = (256, 256, 3)
STRIDE = 256 * 256 * 3


def select(rows):
    groups = {}
    seen = set()
    result = {s: [] for s in SPLITS}
    for row in rows:
        split = row["split"]
        if split not in result:
            continue
        cid = row["clip_id"]
        group = row["group_id"]
        if groups.setdefault(group, split) != split or cid in seen:
            raise ValueError("Source leakage or repeated clip")
        seen.add(cid)
        if row["mode"] in ("B1", "B3"):
            result[split].append(dict(clip_id=cid, group_id=group, y=int(row["y_v"]),
                                      video=row["video"]))
    return result


def indexes(root):
    rows = [None] * 14760
    files = {}
    for i, expected in enumerate(INDEX_HASHES):
        paths = list(root.rglob(f"vetra-2fps-{i}.json"))
        if len(paths) != 1 or digest(paths[0]) != expected:
            raise ValueError(f"Missing, ambiguous or changed cache index {i}")
        ix = json.loads(paths[0].read_bytes())
        if (ix["manifest_sha256"] != MANIFEST or ix["fps"] != FPS
                or ix["media_sha256"] != media_hash()
                or ix["pipeline_id"] != "scratch-" + fingerprint(FPS)):
            raise ValueError("Preprocessing mismatch")
        rows[i::3] = ix["items"]
        for key, (size, sha) in ix["files"].items():
            if key.endswith("-video"):
                files[key] = paths[0].parent / (key + ".z"), size, sha
    result = select(rows)
    for s, expected in zip(SPLITS, [(4944, 2453), (2622, 1324)]):
        if Counter(r["y"] for r in result[s]) != dict(enumerate(expected)):
            raise ValueError(f"Unexpected {s} counts")
    return result, files


def stage_video(data, files, stage):
    # Chunks mix splits. Verify whole compressed blocks, then copy only allowed
    # byte ranges. No held-out crop is materialized as a sample or staged.
    stage.mkdir(parents=True, exist_ok=True)
    by_chunk = defaultdict(list)
    total = 0
    views = {}
    for s in SPLITS:
        for row in data[s]:
            key, offset, count = row["video"]
            by_chunk[key].append((offset, count, total))
            views[row["clip_id"]] = (total, total + count)
            total += count
    if shutil.disk_usage(stage).free < total * STRIDE:
        raise OSError("Insufficient disk for development frames")
    path = stage / "m1a.rgb"
    with path.open("xb") as f:
        f.truncate(total * STRIDE)

    def unpack(key):
        src, size, sha = files[key]
        buf = memoryview(zlib.decompress(src.read_bytes()))
        if len(buf) != size or hashlib.sha256(buf).hexdigest() != sha:
            raise ValueError("Damaged chunk " + key)
        with path.open("r+b") as f:
            for offset, count, start in by_chunk[key]:
                end = offset + count * STRIDE
                if offset < 0 or count < 2 or end > size:
                    raise ValueError("Invalid crop range")
                f.seek(start * STRIDE)
                f.write(buf[offset:end])

    with ThreadPoolExecutor(max_workers=4) as pool:
        for n, _ in enumerate(pool.map(unpack, by_chunk), 1):
            if n % 12 == 0 or n == len(by_chunk):
                print("RGB blocks", n, "/", len(by_chunk), flush=True)
    frames = np.memmap(path, dtype=np.uint8, mode="c", shape=(total, *FRAME))
    return {cid: frames[start:end] for cid, (start, end) in views.items()}
