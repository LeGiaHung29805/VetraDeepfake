"""Score only immutable receipts. Reference labels enter after inference, never via prompts."""

from collections import Counter, defaultdict

from .controller import grade_data
from .corpus import chunks, inventory
from .experiment import (
    dev_cutoffs,
    eligible_for_rerank,
    feature_texts,
    prepare,
    source_data,
)
from .lesson import (
    MODES,
    cited_call,
    explain_call,
    rank_call,
    registry,
    rewrite_call,
    understand,
    variants,
    vector,
)
from .pairs import check_matrix, digest, exclusive, read, require
from .provider import DIM, VERSIONS
from .report import judge_method, live_cost, times
from .retrieve import (
    choose,
    order,
    pack,
    requirements,
    rewrite,
    scores,
    search_text,
    top,
)
from .score import compare, matches, proposal_metrics, rank_metrics, rate


def value(row):
    return row["data"]["value"] if row and row["state"] == "SUCCEEDED" else None


def accounting(rows, views, records):
    """Only register original LIVE inputs. One row per unique wire."""
    allowed = {c.wire: c for c in registry(rows, views)}
    calls = {}
    groups = defaultdict(list)
    vectors = {}
    as_text = {}
    for mode, text in feature_texts(views):
        as_text.setdefault(text, mode)
    for view in views:
        if view["route"] == "lookup":
            as_text.update({search_text(q): "Q2" for q in variants(view["query"])})
    by_wire = {vector(t).wire: t for t in as_text}
    for row in records:
        wire = row["wire"]
        require(
            wire in allowed and wire not in calls and row["step"] == allowed[wire].step,
            "BAD_RECEIPT",
        )
        calls[wire] = row
        if row["state"] == "IN_FLIGHT":
            continue
        data = row["data"]
        require(
            data.get("kind") == "LIVE"
            and data.get("request") == wire
            and isinstance(data.get("metadata"), dict)
            and data["metadata"].get("version") == data.get("version")
            and data["metadata"].get("name") == "models/" + str(data.get("model"))
            and data.get("model") in VERSIONS
            and data.get("access") == "FREE"
            and data.get("version") == VERSIONS.get(data.get("model")),
            "NO_LIVE_PROVENANCE",
        )
        if row["step"] == "EMB":
            text = by_wire[wire]
            groups[as_text[text]].append(row)
            if (v := value(row)) is not None:
                require(
                    len(v) == DIM and abs(sum(x * x for x in v) - 1) < 1e-6,
                    "INVALID_VECTOR",
                )
                vectors[text] = v
    return calls, vectors, {k: live_cost(v)["EMB"] for k, v in groups.items()}


def paired(stories, gold, cases, rows, calls):
    predictions = {}
    attempted = set()
    trace = []
    for r in rows:
        ref = r["ref"]
        for turn, frame in enumerate(r["turns"]):
            wire = understand(frame).wire
            trial = calls.get(wire)
            if not trial or trial["state"] == "IN_FLIGHT":
                continue
            attempted.add((ref, turn))
            out = predictions[ref, turn] = value(trial)
            expected = gold[ref]["probe" if turn else "proposal"]
            trace.append(
                {
                    "ref": ref,
                    "turn": turn,
                    "ok": matches(expected, out),
                    "state": trial["state"],
                    "error": trial["data"].get("error"),
                    "output": out,
                }
            )
    all_pairs = judge_method(stories, gold, cases, "G1", predictions)
    complete = [
        s
        for s in stories
        if all((s["id"] + "-" + a, t) in attempted for a in "ab" for t in (0, 1))
    ]
    common = {
        m: judge_method(complete, gold, cases, m, predictions if m == "G1" else None)
        for m in ("G1", "M0", "M1", "M2")
    }
    differences = [
        (s["family"], *(common[m]["pairs"][s["id"]]["decisions"] for m in ("M2", "G1")))
        for s in complete
    ]

    def part(t):
        return [
            (gold[k]["probe" if n else "proposal"], predictions[k, n])
            for k, n in sorted(attempted)
            if n == t
        ]

    return {
        "trace": trace,
        "all_planned": all_pairs,
        "complete_pairs": len(complete),
        "same_pairs": common,
        "G1-M2": compare(differences),
        "changes_sent": proposal_metrics(part(0)),
        "probes_sent": proposal_metrics(part(1)),
        "sent": len(attempted),
        "planned": len(rows) * 2,
    }


def process_ranks(rows, views, calls, vectors, thresholds):
    """Return predictions, not scores. All mechanics are independent of the referee."""
    result = []
    timing = defaultdict(list)
    for row, view in zip(rows, views, strict=True):
        if view["route"] != "lookup":
            continue
        q = view["query"]
        qs = {"Q0": q["Q0"], "Q1": q["Q1"]}
        ids = value(calls.get(rewrite_call(q).wire))
        if ids:
            qs["Q2"] = rewrite({"ids": ids}, q)
        for query, text in qs.items():
            for mode in MODES:
                for label, pool in (("pure", inventory()), ("filtered", view["legal"])):
                    index = {c.key: c for c in pool}
                    priority = {k: c.priority for k, c in index.items()}
                    dt = {}
                    raw = scores(pool, mode, text, vectors, timings=dt)
                    needs = requirements(q["Q0"], view["legal"])
                    for method, dist in raw.items():
                        key = f"{label}/{mode}/{query}/{method}"
                        timing[key].append(round(dt[method], 6))
                        ranked = order(dist, priority)
                        allowed = {c.key for c in view["legal"]}
                        # Pure ranks are diagnostic. Only filtered, eligible content can be packed.
                        eligible_rank = [index[k] for k in ranked[:3] if k in allowed]
                        bundle = (
                            pack(eligible_rank, needs) if label == "filtered" else ()
                        )
                        chosen = (
                            choose(top(dist, priority), thresholds[mode].get(method))
                            if bundle
                            else None
                        )
                        if chosen not in {c.key for c in bundle}:
                            chosen = None
                        result.append(
                            {
                                "ref": row["ref"],
                                "key": key,
                                "ranked": ranked,
                                "claims": [c.topic for c in bundle],
                                "chosen": chosen,
                                "stage_error": bool(
                                    ranked and ranked[0] not in allowed
                                ),
                            }
                        )
    return result, {k: times(v) for k, v in timing.items()}


def summarize_ranks(trials, rows, views, gold):
    lookup = {r["ref"]: v for r, v in zip(rows, views, strict=True)}
    by_key = defaultdict(dict)
    for t in trials:
        by_key[t["key"]][t["ref"]] = t
    summary = {}
    topic = {c.topic: c.key for c in inventory()}
    negatives = [ref for ref in lookup if not gold[ref]["needs"]]
    for key, data in by_key.items():
        tested = []
        joint = []
        for ref, t in data.items():
            truth = gold[ref]["needs"]
            expected = [topic[idea] for idea in truth]
            selected = t["chosen"]
            tested.append((expected, truth, t["ranked"], t["claims"], selected))
            if len(truth) > 1:
                joint.append(set(truth) <= set(t["claims"]))
        if key.startswith("filtered/"):
            # These controls have already stopped locally. Never reward a missing LIVE vector.
            tested.extend(
                ([], [], [], [], None)
                for ref in negatives
                if lookup[ref]["route"] != "lookup"
            )
        stats = rank_metrics(tested)
        stats["bad_stage"] = sum(t["stage_error"] for t in data.values())
        stats["joint"] = rate(sum(joint), len(joint))
        stats["calibrated_pack"] = rate(
            sum(
                t["chosen"] is not None
                and bool(gold[k]["needs"])
                and set(gold[k]["needs"]) <= set(t["claims"])
                for k, t in data.items()
            ),
            stats["positive"],
        )
        if key.startswith("pure/"):
            for field in (
                "precision",
                "recall",
                "reject",
                "packed",
                "calibrated_pack",
                "joint",
            ):
                stats.pop(field)
        summary[key] = stats
    return summary


def g4(rows, views, calls, vectors, gold, trials):
    accepted = Counter()
    planned = Counter()
    sent = Counter()
    valid = Counter()
    cases = []
    elapsed = []
    rank_delta = []
    main = {t["ref"]: t for t in trials if t["key"] == "filtered/K0/Q1/R4"}
    for row, view in zip(rows, views, strict=True):
        ref = row["ref"]
        if view["route"] == "miss":
            step = "G4b"
            task = explain_call(view)
            expected = 2
            needed = []
        elif view["route"] == "lookup":
            step = "G4a"
            ranked, rerank = eligible_for_rerank(view, vectors)
            task = cited_call(view, ranked)
            needed = gold[ref]["needs"]
            expected = len(needed)
            if rerank:
                reranker = rank_call(view["query"]["Q1"], ranked)
                rr = calls.get(reranker.wire)
                keyset = {c.key: c.topic for c in ranked}
                new = value(rr)
                before = [c.topic for c in ranked]
                after = [keyset[k] for k in (new or [])]
                rank_delta.append(
                    {
                        "ref": ref,
                        "sent": bool(rr),
                        "accepted": new is not None,
                        "before": before[0] in needed,
                        "after": bool(after and after[0] in needed),
                        "complete": set(needed) <= set(after),
                    }
                )
        else:
            continue
        planned[step] += 1
        planned[step + "_claims"] += expected
        row_result = calls.get(task.wire) if task else None
        data = value(row_result)
        outcome = "NOT_SENT" if task else "INCOMPLETE_PACK"
        checked = 0
        if row_result and row_result["state"] != "IN_FLIGHT":
            sent[step] += 1
            sent[step + "_claims"] += expected
            outcome = row_result["state"]
            if data:
                checked = data["count"]
                accepted[step + "_claims"] += checked
                if checked == expected and (
                    step == "G4b" or set(needed) == set(data["claims"])
                ):
                    accepted[step] += 1
                    valid[step] += int(step == "G4b" or main[ref]["chosen"] is not None)
            if step == "G4a":
                entry = calls.get(vector(search_text(view["query"]["Q1"])).wire)
                if entry:
                    elapsed.append(
                        sum(
                            t["data"].get("validated_ms", t["data"]["ms"])
                            for t in [entry, row_result]
                        )
                    )
        cases.append(
            {
                "ref": ref,
                "step": step,
                "expected": expected,
                "verified": checked,
                "status": outcome,
                "calibrated": main[ref]["chosen"] is not None if ref in main else None,
            }
        )
    return {
        "cases": cases,
        "G3": rank_delta,
        "network_embedding_plus_generation_ms": times(elapsed),
        **{
            s: {
                "planned": planned[s],
                "sent": sent[s],
                "accepted": accepted[s],
                "observed": rate(accepted[s], sent[s]),
                "bound": rate(accepted[s], planned[s]),
                "after_threshold": rate(valid[s], planned[s]),
                "accepted_claims": accepted[s + "_claims"],
                "coverage": rate(accepted[s + "_claims"], sent[s + "_claims"]),
                "claim_lower_bound": rate(
                    accepted[s + "_claims"], planned[s + "_claims"]
                ),
                "rendered_user_claims": None,
            }
            for s in ("G4a", "G4b")
        },
    }


def spending(rows, views, calls, conversations):
    """Account for shared Q0 only once. Do not divide by unobserved successes."""
    cost = {}
    totals = defaultdict(list)
    seen = set()
    for row, view in zip(rows, views, strict=True):
        ref = row["ref"]
        requests = [understand(f).wire for f in row["turns"]]
        if view["route"] == "lookup":
            q = view["query"]
            requests.extend(vector(search_text(q[k])).wire for k in ("Q0", "Q1"))
            g2 = rewrite_call(q)
            requests.append(g2.wire)
            if ids := value(calls.get(g2.wire)):
                requests.append(vector(search_text(rewrite({"ids": ids}, q))).wire)
            if len(view["legal"]) >= 2:
                requests.append(rank_call(q["Q1"], view["legal"]).wire)
            if item := cited_call(view, view["legal"]):
                requests.append(item.wire)
        if view["route"] == "miss":
            requests.append(explain_call(view).wire)
        fresh = [calls[k] for k in requests if k in calls and k not in seen]
        seen.update(requests)
        sums = [c["paid"] for c in fresh]
        cost[ref] = {
            "allocated": len(fresh),
            "known_micro_usd": sum(v for v in sums if v is not None),
            "unpriced": sums.count(None),
        }
        totals[ref[:-2]].extend(sums)
    g1 = [r for r in calls.values() if r["step"] == "G1"]
    correct = conversations["same_pairs"]["G1"]["pairs4"]["n"]
    denominator = (
        sum(r["paid"] for r in g1) / correct
        if correct and all(r["paid"] is not None for r in g1)
        else None
    )
    return {
        "arm": cost,
        "G1_micro_usd_per_correct_pair": denominator,
        "pair": {
            p: {
                "known_micro_usd": sum(x for x in t if x is not None),
                "unpriced": t.count(None),
            }
            for p, t in totals.items()
        },
    }


def evaluate(rows, m, folder, trials):
    local, stories, _, views = prepare(rows, m["source"]["run"])
    calls, vectors, by_input = accounting(rows, views, trials)
    cuts = {k: dev_cutoffs(k, vectors) for k in MODES}
    if (folder / "cutoffs.json").exists():
        lock = read(folder / "cutoffs.json")
        require(lock["pin"] == digest(m) and lock["values"] == cuts, "CUTOFF_CHANGE")
    rankings, measured = process_ranks(rows, views, calls, vectors, cuts)
    # Keep first cold-index wall times so offline rescoring is byte reproducible.
    path = folder / ("latency-" + digest([digest(trials), rankings])[:16] + ".json")
    if not path.exists():
        exclusive(path, measured)
    timing = read(path)
    # Deliberately load labels only after all ranking decisions.
    gold = grade_data(local)
    cases = source_data(m["source"]["run"])[2]
    matrix = check_matrix(
        [
            (gold[r["ref"]]["bucket"], len(v.get("legal", ())))
            for r, v in zip(rows, views, strict=True)
        ]
    )
    comparisons = paired(stories, gold, cases, rows, calls)
    generated = g4(rows, views, calls, vectors, gold, rankings)
    quality = summarize_ranks(rankings, rows, views, gold)
    empty = [
        pack((), requirements(v["query"]["Q0"], v["legal"]))
        for v in views
        if v["route"] == "lookup"
    ]
    g2 = [
        calls.get(rewrite_call(v["query"]).wire)
        for v in views
        if v["route"] == "lookup"
    ]
    docs = [(mode, text) for mode, text in feature_texts(views) if mode in MODES]
    all_texts = list(feature_texts(views))
    return {
        "source": "LIVE" if trials else "NOT_RUN",
        "status": m["status"],
        "kappa": m["kappa"],
        "inputs": m["inputs"],
        "previous": m["previous"],
        "authorization_usd": 0,
        "versions": VERSIONS,
        "calls_digest": digest(trials),
        "settings": cuts,
        "matrix": matrix,
        "no_retrieval_pack": rate(sum(bool(t) for t in empty), len(empty)),
        "Q2": {
            "planned": len(g2),
            "sent": sum(bool(r) for r in g2),
            "accepted": sum(value(r) is not None for r in g2),
            "fallback_Q1": sum(
                bool(r) and r["state"] not in {"SUCCEEDED", "IN_FLIGHT"} for r in g2
            ),
        },
        "reused_vectors": {
            "index": len(docs) - len({t for _, t in docs}),
            "all": len(all_texts) - len({t for _, t in all_texts}),
        },
        "received": len(trials),
        "usage": live_cost(trials),
        "vectors": len(vectors),
        "embeddings": by_input,
        "inference": comparisons,
        "generation": generated,
        "allocation": spending(rows, views, calls, comparisons),
        "ranks": quality,
        "rank_trace": rankings,
        "local_rank_ms": timing,
        "routes": dict(Counter(v["route"] for v in views)),
        "R0": "NO_005_MAPPING",
        "documents": {
            mode: {
                "vectors": len(parts),
                "preserved": sum(
                    next(c for c in inventory() if c.key == k).context in text
                    for k, _, text in parts
                ),
                "parents": len({k for k, _, _ in parts}),
            }
            for mode in MODES
            if (parts := chunks(inventory(), mode))
        },
    }
