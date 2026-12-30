"""Separate the referee, HTTP controller and inference processes."""

import json
import os
import subprocess
import sys

from .pairs import (
    ROOT,
    SEED,
    adjudicate,
    digest,
    dump,
    exclusive,
    historical,
    previous_runs,
    read,
    require,
    rights,
    validate_rows,
)
from .score import matches


def truth(release):
    return ROOT / "referee" / release / "gold.json"


def grade_data(manifest):
    gold = read(truth(manifest["release"]))
    require(digest(gold) == manifest["gold"], "GOLD_CHANGED")
    return gold


def keys(rows):
    return [
        (row, arm, row["id"] + "-" + letter)
        for row in rows
        for arm, letter in enumerate("ab")
    ]


def freeze_local(folder, release, policy, *, raters=None):
    from backend.app.vee.bundle import load_bundle

    from .pairs import NAME, fold

    require(
        NAME.fullmatch(release) and folder.resolve().is_relative_to(ROOT.resolve()),
        "RELEASE",
    )
    rights(policy, "local")
    rows = read(folder / "inputs.json")
    gold = read(truth(release))
    require(set(gold) == {key for _, _, key in keys(rows)}, "MISSING_LABEL")
    old = historical()
    validate_rows(rows, old)
    prior = previous_runs()
    require(release not in prior, "OLD_RUN")
    rating = None
    agreement = None
    if raters is not None:
        # The private custodian must provide two pre-registered ballots without predictions.
        papers = [read(p) for p in raters]
        require(
            len(papers) == 3 and len({p["rater"] for p in papers}) == 3,
            "SEPARATE_RATERS",
        )
        require(
            all(
                p["release"] == release
                and p["inputs"] == digest(rows)
                and p["blind"] is True
                for p in papers
            ),
            "RATINGS_UNBOUND",
        )
        action, agreement = adjudicate(*(p["actions"] for p in papers), list(gold))
        require(
            action == {k: v["state"]["action"] for k, v in gold.items()},
            "ACTION_DISAGREEMENT",
        )
        rating = digest(papers)
        exclusive(
            truth(release).parent / "rating-lock.json",
            {
                "digest": rating,
                "agreement": agreement,
                "sources": [digest(p) for p in papers],
            },
        )
    manifest = {
        "release": release,
        "rights": policy,
        "lane": "local",
        "inputs": digest(rows),
        "gold": digest(gold),
        "status": "INDEPENDENT" if rating else "PILOT",
        "rating": rating,
        "kappa": agreement,
        "previous": digest(prior),
        "source": None,
        "corpus": None,
        "allow": [],
        "budget": 0,
        "generation": 0,
        "embedding": 0,
        "config": digest(
            [
                SEED,
                load_bundle().digest,
                "paired-v1",
                "M2-M1",
                10000,
                sorted({digest(fold(x["text"])) for x in old}),
            ]
        ),
    }
    exclusive(folder / "manifest.json", manifest)
    return digest(manifest)


def worker(frames):
    # stdin contains only the utterance and bounded option set. All predictions are
    # committed before the independent scoring pass. No secret or file handle inheritance.
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "LANG"}
    }
    proc = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-X",
            "utf8",
            "-c",
            (
                "import os,sys,runpy; sys.path.insert(0,os.getcwd());"
                "runpy.run_module('scripts.vee_context.predict',run_name='__main__')"
            ),
        ],
        check=False,
        input=dump(frames),
        env=env,
        capture_output=True,
        timeout=45,
    )
    require(proc.returncode == 0, "PREDICTOR_FAILED")
    result = json.loads(proc.stdout)
    require(len(result) == len(frames), "PREDICTOR_INCOMPLETE")
    return result


def run_local(rows, manifest, out):
    from .local import episode

    gold = grade_data(manifest)
    paths = []
    for row, arm, key in keys(rows):
        dest = out / (key + ".json")
        paths.append(dest)
        if dest.exists():
            require(read(dest)["pin"] == digest(manifest), "OLD_PARTIAL")
            continue

        def command(frame, first, key=key):
            label = gold[key]
            match = matches(
                {k: v for k, v in label["proposal"].items() if k in first}, first
            )
            if match and first["decision"] == "SUGGEST":
                chosen = [first["intent"].lower(), first["target"], first["selections"]]
                require(chosen == label["command"], "WRONG_COMMAND")
                return chosen
            # The owner does not accept an incorrect change. Standardized manual command
            # is separately labeled and never credited to an incorrect first answer.
            return label["command"]

        result = episode(row["prefix"], row["delta"][arm], row["probe"], command)
        result["pin"] = digest(manifest)
        result["arm"] = key
        exclusive(dest, result)
        print(
            "HTTPS",
            len(paths),
            "of",
            2 * len(rows),
            result["request_count"],
            flush=True,
        )
    if not (out / "predictions.json").exists():
        frames = [f for p in paths for f in read(p)["frames"]]
        results = worker(frames)
        exclusive(
            out / "predictions.json",
            {
                "pin": digest(manifest),
                "frames": digest(frames),
                "results": results,
                "episodes": {p.stem: digest(read(p)) for p in paths},
            },
        )
    return read(out / "predictions.json")["episodes"]
