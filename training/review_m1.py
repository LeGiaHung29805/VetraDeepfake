"""Verify M1 pilot artifacts and compare validation predictions on the same pinned clips."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import torch

from assets import digest
from m1a_cache import FPS, INDEX_HASHES, MANIFEST, fingerprint, indexes
from m1a_screen import metrics, pooled, sampling_plan
from media import decode, face_samples
from pipeline import dump
from review_m1a import require, review, verify_metrics


def read(path):
    return json.loads(path.read_bytes())


def align(ref, rows):
    """Bind labels and scores to pinned clip IDs, independent of file order."""
    by_id = {r["clip_id"]: r for r in rows}
    require(len(by_id) == len(rows) == len(ref), "Missing or repeated clip")
    output = []
    for item in ref:
        r = by_id.get(item["clip_id"])
        require(r is not None and (r["group_id"], int(r["y_v"]), r["frames"]) ==
                (item["group_id"], item["y"], item["video"][2]), "Clip metadata mismatch")
        output.append(float(r["z_v"]))
    require(np.isfinite(output).all(), "Invalid validation score")
    return np.array(output)


def baselines(base, ref):
    # Legacy probabilities are used only for rank-based metrics on validation.
    old = base/"m1a-measured"/"m1a_scores.json"
    require(digest(old) == "73ee0a7492ad724bf32cbed7d3b8b4df0ad8934fac866c716faa0d6848c3e7a6",
            "Unexpected V1 score archive")
    data = read(old)["validation"]
    pairs = {cid: (int(label), float(p)) for cid, label, p in data}
    require(len(pairs) == len(data) == len(ref), "V1 coverage mismatch")
    v1 = []
    for r in ref:
        label, score = pairs[r["clip_id"]]
        require(label == r["y"] and 0 <= score <= 1, "Invalid V1 label or score")
        v1.append(score)
    root = base/"vetra-result-1"
    ix = read(root/"index.json")
    require(ix["manifest_sha256"] == MANIFEST and ix["pipeline_id"] == fingerprint(FPS)
            and ix["scores_sha256"] == digest(root/"scores.csv") ==
            "0683087ae55928ef1f24aac1cd6b7f780b51449296c8fff534702c6a0e98082c",
            "Unexpected frozen scores")
    # Legacy CSV has one mean logit per clip, no frame counts. Verify IDs, groups and labels.
    with (root/"scores.csv").open(encoding="utf8", newline="") as f:
        c = [r for r in csv.DictReader(f) if r["split"] == "validation"]
    rows = {r["clip_id"]: r for r in c}
    require(len(rows) == len(c) == len(ref), "Frozen validation coverage mismatch")
    frozen = []
    for item in ref:
        row = rows[item["clip_id"]]
        require((row["group_id"], int(row["y_v"])) == (item["group_id"], item["y"]),
                "Frozen score metadata mismatch")
        frozen.append(float(row["z_v"]))
    require(np.isfinite(frozen).all(), "Invalid frozen logits")
    return {"M1A-V1": np.array(v1), "M1C-Xception": np.array(frozen)}


def paired_recall(ref, first, second, seed=44, repeats=2000):
    """Conditional validation differences at fixed thresholds, not a test-set claim."""
    y = np.array([r["y"] for r in ref])
    thresholds = [metrics(y, z)["threshold_logit"] for z in (first, second)]
    if None in thresholds:
        return None
    a, b = first >= thresholds[0], second >= thresholds[1]
    groups, inverse = np.unique([r["group_id"] for r in ref], return_inverse=True)
    positives = np.bincount(inverse, weights=y)
    diff = np.bincount(inverse, weights=y*(a.astype(int)-b.astype(int)))
    rng = np.random.default_rng(seed)
    deltas = []
    for _ in range(repeats):
        sample = rng.integers(0, len(groups), size=len(groups))
        denom = positives[sample].sum()
        if denom:
            deltas.append(float(diff[sample].sum()/denom))
    return dict(delta=float(diff.sum()/y.sum()), groups=len(groups), valid=len(deltas),
                only_first=int((a & ~b & (y==1)).sum()), only_second=int((~a & b & (y==1)).sum()),
                interval=np.percentile(deltas,[2.5,97.5]).tolist()
                if len(groups)>=10 and len(deltas)>=1900 else None)


def feature_stats(checkpoint, name):
    """Running statistics from training only. Input scales are fixed by the transform."""
    state = torch.load(checkpoint, map_location="cpu", weights_only=True)
    channels = {"E01":0,"E02":1,"E03":64,"E03-W":3,"E04":1}[name]
    stats = {}
    for key, mean in state.items():
        if not key.endswith(".running_mean"):
            continue
        prefix = key.removesuffix(".running_mean")
        var = state[prefix+".running_var"]
        count = int(state[prefix+".num_batches_tracked"])
        require(count > 0 and torch.isfinite(mean).all() and torch.isfinite(var).all()
                and (var>=0).all(), "Invalid training BatchNorm statistics")
        stats[prefix] = dict(mean=mean.tolist(), variance=var.tolist(), batches=count)
    require(len(stats) == (6 if channels else 4), "Missing normalization statistics")
    return dict(rgb=[3,128,128], extra=[channels,32,32] if channels else None,
                embedding=288 if channels else 256, batch_norm=stats)


def screens(roots, cache, probe):
    results = {}
    features = {}
    for root in roots:
        verified = review(root, cache, probe)
        for name in verified:
            folder = root/name
            r = read(folder/"train_report.json")
            required = dict(seed=44, epochs=5, patience=5, batch=2, accumulate=4, optimizer="AdamW",
                            lr=.001, loss="BCEWithLogits", weight_decay=.01)
            require(all(r[k] == v for k,v in required.items()) and len(r["history"])==5,
                    "Incompatible 5-epoch screen")
            require(r["sampling_sha256"] ==
                    "d27044b1e8059c7b6b407727790febb5e9d7d4f287ff0ed954d54402f18b2f22",
                    "Not the screen01 schedule")
            vectors = pooled([np.array(x["logits"]) for x in read(folder/"validation.json")])
            features[name] = feature_stats(folder/"best.pt", name)
            for p,z in vectors.items():
                key = name+"/"+p
                require(key not in results, "Repeated trial")
                results[key] = z
    return results, features


def head_hashes(width, seed):
    """Reproduce nn.Linear reset_parameters with or without fused multiply-add."""
    gen = torch.Generator(device="cpu").manual_seed(seed)
    u = torch.rand(width+1, generator=gen, dtype=torch.float32).numpy()
    bound = np.float32(1/np.sqrt(width))
    separate = u*(np.float32(2)*bound)-bound
    fused = ((u.astype(np.float64)*2-1)*float(bound)).astype(np.float32)
    return {hashlib.sha256(x.tobytes()).hexdigest() for x in (separate, fused)}


def verify_pair(root, data, probe):
    import m1_pair as pair
    protocol = read(root/"protocol.json")
    summary = read(root/"summary.json")
    arch, seed, phase = (protocol[k] for k in ("arch","seed","phase"))
    config = dict(schema="vetra.m1.pair.1", manifest_sha256=MANIFEST,
                  pipeline_id="scratch-"+fingerprint(FPS), index_sha256=list(INDEX_HASHES),
                  samples={s:pair.sample_key(rows) for s,rows in data.items()},
                  imagenet_sha256=pair.ARCH[arch][2], imagenet_url=pair.ARCH[arch][1].url,
                  synthetic=False, target="y_v", trainable="all", pooling="mean_logit",
                  preprocessing="RGB224-bilinear-antialias-ImageNet", optimizer="AdamW",
                  loss="BCEWithLogits", batch=2, accumulate=4, weight_decay=.01, fps=FPS)
    require(all(protocol[k] == v for k,v in config.items()), "Different pair protocol")
    for name in ("m1_pair","m1a_cache","m1a_screen","train","evaluate","media"):
        src = Path(__file__).with_name(name+".py").read_text(encoding="utf8")
        require(hashlib.sha256(src.encode()).hexdigest() == protocol["source_sha256"][name],
                "Source changed: "+name)
    epochs = {"pilot":1,"rates":5,"confirm":25}[phase]
    require(protocol["epochs"] == epochs and seed in ((44,45,46) if phase=="confirm" else (44,)),
            "Invalid budget")
    schedule = sampling_plan(data["train"], seed, epochs)
    require(protocol["sampling_sha256"] == digest(root/"sampling.json") and
            read(root/"sampling.json") == [[list(x) for x in row] for row in schedule],
            "Sample order mismatch")
    ref = data["validation"]
    labels = np.array([r["y"] for r in ref])
    images = face_samples(decode(probe,FPS)[0],FPS)[0]
    require(len(images) >= 2, "Invalid probe")
    scores, ap = {}, {}
    rates = pair.RATES if phase=="rates" else (pair.RATES[0] if phase=="pilot" else summary["lr"],)
    initial_heads = set()
    for rate in rates:
        require(rate in pair.RATES, "Unknown learning rate")
        ap[rate] = {}
        for group in ("A","B"):
            folder = root/f"{arch}-{group}-{rate}"
            r = read(folder/"report.json")
            net, head = pair.model(arch, seed)
            width = net.classifier[-1].in_features if arch=="E" else net.fc.in_features
            allowed = head_hashes(width, seed)
            initial_heads.add(r["head_sha256"])
            require(r["group"]==group and r["lr"]==rate and head in allowed
                    and r["head_sha256"] in allowed and len(initial_heads)==1,
                    "Group, rate or head mismatch")
            require(digest(folder/"best.pt") == r["checkpoint_sha256"] and
                    digest(folder/"validation.json") == r["validation_sha256"], "Artifact mismatch")
            net.load_state_dict(torch.load(folder/"best.pt", map_location="cpu", weights_only=True))
            with torch.inference_mode():
                logits = net.eval()(pair.batch_images(images,"cpu")).flatten()
            require(len(logits)==len(images) and bool(torch.isfinite(logits).all()), "Invalid probe")
            z = align(ref, read(folder/"validation.json"))
            actual = metrics(labels,z)
            verify_metrics({"P01":actual},{"P01":r["validation"]})
            require([h["epoch"] for h in r["history"]] == list(range(1,epochs+1)) and
                    r["best"] == max(r["history"],key=lambda h:h["val_ap"]) and
                    abs(actual["ap"]-r["best"]["val_ap"]) < 1e-6, "Invalid best epoch")
            scores[folder.name] = z
            ap[rate][group] = r["best"]["val_ap"]
            require(summary["best_ap"][str(rate)][group]==ap[rate][group],"Summary mismatch")
    if phase=="rates":
        require(pair.choose_lr(ap)==summary["lr"], "Incorrect shared learning rate")
    if protocol["legacy"]:
        folder = root/"imagenet01"
        r = read(folder/"report.json")
        require(r["checkpoint_sha256"] == pair.LEGACY and
                digest(folder/"validation.json")==r["validation_sha256"], "Legacy hash mismatch")
        z = align(ref,read(folder/"validation.json"))
        verify_metrics({"P01":metrics(labels,z)},{"P01":r["validation"]})
        scores["M1B-imagenet01"] = z
    return scores


def verify_recipes(root, data, probe):
    from m1_recipes import RECIPES, SmallCNN, pos_weight, prepare
    from review_m1a import verify_source
    from m1a_screen import evaluate
    ref = data["validation"]
    y = np.array([r["y"] for r in ref])
    images = face_samples(decode(probe,FPS)[0],FPS)[0]
    require(len(images)>=2,"Missing probe")
    require(digest(root/"sampling.json") ==
            "d27044b1e8059c7b6b407727790febb5e9d7d4f287ff0ed954d54402f18b2f22",
            "Different recipe schedule")
    source = Path(__file__).with_name("m1_recipes.py").read_text(encoding="utf8")
    results = {}
    for folder in sorted(root.iterdir()):
        if not folder.is_dir():
            continue
        key = folder.name
        name, lr, kind = RECIPES[key]
        r = read(folder/"train_report.json")
        verify_source(r)
        require(r["source_sha256"]["m1_recipes"] == hashlib.sha256(source.encode()).hexdigest(),
                "Recipe source changed")
        config = dict(schema="vetra.m1.recipes.1", feature="E01", model="M1A", seed=44,
                      synthetic=False, target="y_v", epochs=5, batch=2, accumulate=4, fps=FPS,
                      manifest_sha256=MANIFEST, index_sha256=list(INDEX_HASHES),
                      pipeline_id="scratch-"+fingerprint(FPS), sampling_sha256=digest(root/"sampling.json"),
                      counts={k:len(rows) for k,rows in data.items()}, weight_decay=.01,
                      optimizer=name, lr=lr, loss=kind, recipe=key)
        require(all(r[k]==v for k,v in config.items()),"Incompatible recipe")
        weight = pos_weight(data["train"]) if kind=="B02" else 1.
        require(abs(r["positive_weight"]-weight)<1e-6,"Class weight mismatch")
        require(r["checkpoint_sha256"]==digest(folder/"best.pt") and
                r["validation_sha256"]==digest(folder/"validation.json"),"Recipe hash mismatch")
        net = SmallCNN(3)
        net.load_state_dict(torch.load(folder/"best.pt",map_location="cpu",weights_only=True))
        evaluate(net,[prepare(images,"E01","cpu")],[len(images)],"cpu")
        rows = read(folder/"validation.json")
        values = pooled([np.array(row["logits"]) for row in rows])
        for row, item in zip(rows,ref,strict=True):
            require((row["clip_id"],row["group_id"],row["y_v"],len(row["logits"])) ==
                    (item["clip_id"],item["group_id"],item["y"],item["video"][2]),
                    "Different recipe validation set")
        actual = {p:metrics(y,z) for p,z in values.items()}
        verify_metrics(actual,r["validation"])
        require([h["epoch"] for h in r["history"]]==list(range(1,6)) and
                r["best"]==max(r["history"],key=lambda h:h["val_ap"]) and
                abs(actual["P01"]["ap"]-r["best"]["val_ap"])<1e-6,"Recipe selection changed")
        results.update({key+"/"+p:z for p,z in values.items()})
    require(bool(results),"No recipe results")
    return results


def long_runs(roots, cache, probe):
    results = {}
    for root in roots:
        verified = review(root, cache, probe)
        for name in verified:
            folder = root/name
            r = read(folder/"train_report.json")
            config = dict(epochs=25, patience=5, batch=2, accumulate=4, optimizer="AdamW",
                          lr=.001, loss="BCEWithLogits", weight_decay=.01)
            require(r["seed"] in (44,45,46) and all(r[k]==v for k,v in config.items()),
                    "Different long-run protocol")
            last = len(r["history"])
            require(1 <= last <= 25 and list(range(1,last+1)) == [h["epoch"] for h in r["history"]],
                    "Invalid training history")
            best = -1.
            for step in r["history"]:
                if step["val_ap"] > best:
                    best, best_epoch = step["val_ap"], step["epoch"]
                if step["epoch"] - best_epoch == 5:
                    require(step["epoch"]==last,"Continued after patience")
            require(last==25 or last-best_epoch==5, "Incomplete confirmation")
            rows = read(folder/"validation.json")
            for p,z in pooled([np.array(x["logits"]) for x in rows]).items():
                key = f'long-{name}-{r["seed"]}/{p}'
                require(key not in results, "Repeated confirmation")
                results[key] = z
    return results


def compare(base, screen_roots, pair_root, probe, recipes=None, confirmations=()):
    cache = base/"cache-verified"
    data, _ = indexes(cache)
    ref = data["validation"]
    y = np.array([r["y"] for r in ref])
    vectors = baselines(base, ref)
    screen_scores, features = screens(screen_roots, cache, probe)
    vectors.update(screen_scores)
    if pair_root is not None:
        vectors.update(verify_pair(pair_root, data, probe))
    if recipes is not None:
        vectors.update(verify_recipes(recipes,data,probe))
    vectors.update(long_runs(confirmations,cache,probe))
    rows = {k:metrics(y,z) for k,z in vectors.items()}
    contrasts = {}
    for key in vectors:
        against = None
        if key.startswith("long-"):
            seed = key.split("/")[0].split("-")[-1]
            against = "M1A-V1" if seed=="44" else f"long-E01-{seed}/P01"
        elif "/" in key and key != "E01/P01":
            against = "E01/P01"
        elif key.startswith(("E-B-","R-B-")):
            against = key.replace("-B-","-A-")
        elif key in ("M1B-imagenet01","M1C-Xception"):
            against = "M1A-V1"
        if against != key and against in vectors:
            contrasts[key+" minus "+against] = paired_recall(ref, vectors[key], vectors[against])
    return dict(split="validation",target="y_v",manifest_sha256=MANIFEST, clips=len(ref),
                positives=int(y.sum()), results=rows, paired=contrasts, features=features)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base",type=Path,default=Path("artifacts"))
    parser.add_argument("--screens",type=Path,nargs="+",default=[])
    parser.add_argument("--pair",type=Path)
    parser.add_argument("--recipes",type=Path)
    parser.add_argument("--confirm",type=Path,nargs="+",default=[])
    parser.add_argument("--probe",type=Path,default=Path("tests/fixtures/example/probe.mp4"))
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    torch.set_num_threads(2)
    result = compare(args.base,args.screens,args.pair,args.probe,args.recipes,args.confirm)
    if args.out.exists():
        raise FileExistsError(args.out)
    dump(args.out,result)
    for key,v in result["results"].items():
        a = v["alerts"]
        print(key,round(v["ap"],5),None if not a else (a["tp"],a["fp"],round(a["recall"],5)))
