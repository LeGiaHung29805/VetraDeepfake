"""Assertions for synthetic review data. This module never reads user media or calls services."""

import hashlib
import json
from collections import Counter, defaultdict
from copy import deepcopy

NEW = {f"K{i}" for i in range(23, 41)}
WITHDRAWN = {"K04", "K05"}
ORDER = ["PAUSE", "VERIFY", "INSUFFICIENT", "NO_MATCH"]


def check_register(db, index):
    register = {r["card"]: r for r in db["review_register"]}
    assert len(register) == len(db["review_register"]) == 40
    assert set(register) == set(index["cards"])
    families = {}
    for c in db["claims"]:
        row = register[c["card"]]
        assert (row["review_state"] == "WITHDRAWN") == (c["card"] in WITHDRAWN)
        assert row["card_version"] == c["version"]
        assert row["source_ids"] == [r["source"] for r in c["references"]]
        assert row["families"] == sorted({r["family"] for r in c["references"]})
        assert not c["independent_review"] and not c["publish"]
        assert (
            not row["display_rights"]
            and not row["provider_rights"]
            and not row["publish"]
        )
        if c["card"] in NEW:
            assert len(row["families"]) >= 2
            for ref in c["references"]:
                assert (
                    families.setdefault(ref["source"], ref["family"]) == ref["family"]
                )
    assert len(families) == 31 and len(set(families.values())) == 18
    assert len(db["sources"]) == 80
    for s in db["sources"]:
        assert (
            s["rights"] == "REFERENCE_ONLY"
            and not s["approved"]
            and not s["provider_allowed"]
        )
    prev, release = (index["release"][k] for k in ("TEST_R7", "TEST_R8"))
    assert release["parent"] == prev["id"]
    assert not NEW.intersection(prev["active"])
    assert set(release["active"]) == set(prev["active"]) | NEW
    assert len(release["active"]) == 38 and set(release["withdrawn"]) == WITHDRAWN


def candidate(card, signals, action, release, grant):
    key = card["id"]
    if (
        grant != "SIMULATED_OK"
        or key not in release["active"]
        or key in release["withdrawn"]
    ):
        return False
    if key in {"K07", "K19", "K20", "K40"} and "INSTALL_REQUEST" not in signals:
        return False
    if key == "K08" and "EXPECTED_RECIPIENT_DIFF" not in signals:
        return False
    return (
        action in card["actions"]
        and set(card["requires"]) <= signals
        and not signals.intersection(card["blocks"])
    )


def check_kb(db, index, rule):
    groups = defaultdict(set)
    for row in db["card_probes"]:
        key, kind = row["card"], row["kind"]
        assert row["id"] == key + "_" + kind
        groups[key].add(kind)
        c = index["cards"][key]
        f, other, pending = map(
            set, (row["signals"], row["other_scope"], row["unconfirmed"])
        )
        required = set(c["requires"])
        assert not f & (other | pending)
        assert required - f == other | pending
        assert bool(other) == (kind == "MISSING") and bool(pending) == (
            kind == "UNCONFIRMED"
        )
        assert (row["action"] not in c["actions"]) == (kind == "WRONG_ACTION")
        assert bool(f.intersection(c["blocks"])) == (kind in {"BLOCKED", "CONFLICT"})
        assert (row["release"] == "TEST_R7") == (kind == "OLD_PIN")
        assert row["grant"] == (
            kind if kind in {"REVOKED", "EXPIRED", "NO_RIGHTS"} else "SIMULATED_OK"
        )
        ok = candidate(
            c, f, row["action"], index["release"][row["release"]], row["grant"]
        )
        assert ok == row["eligible"] == (kind == "MATCH"), row["id"]
    assert len(db["card_probes"]) == 162 and set(groups) == NEW
    for key, kinds in groups.items():
        assert kinds == {
            "MATCH",
            "MISSING",
            "BLOCKED",
            "UNCONFIRMED",
            "REVOKED",
            "EXPIRED",
            "NO_RIGHTS",
            "OLD_PIN",
            "CONFLICT" if key in {"K37", "K38"} else "WRONG_ACTION",
        }
    assert len(db["kb_pairs"]) == 20
    for field, count in (("before", 8), ("after", 16)):
        assert sum(bool(row[field]) for row in db["kb_pairs"]) == count
    for row in db["kb_pairs"]:
        facts = set(row["signals"])
        inputs = facts & {
            "AUTH",
            "APP",
            "MISMATCH",
            "PRESS",
            "FIRST",
            "PAY",
            "UNVERIFIED_ORIGIN",
            "RECOVER",
            "DISCLOSE",
        }
        if not inputs:
            inputs.add("NO_CONTENT")
        state = rule(inputs)["action"]
        assert state == row["action"], row["id"]
        for rel, field in (("TEST_R7", "before"), ("TEST_R8", "after")):
            matches = {
                c["id"]: c["priority"]
                for c in db["cards"]
                if candidate(c, facts, state, index["release"][rel], "SIMULATED_OK")
            }
            for specific, generic in (("K23", "K01"), ("K34", "K16")):
                if specific in matches:
                    matches.pop(generic, None)
            order = sorted(matches, key=matches.get)
            # A second card must address a separate need on a reviewed pair.
            allowed = {("K06", "K24"), ("K15", "K24"), ("K25", "K26")}
            expected = order[:2] if tuple(order[:2]) in allowed else order[:1]
            assert expected == row[field], (row["id"], field, expected)


def check_benign(rows, rule):
    groups = defaultdict(list)
    assert len({x["text"].casefold().strip() for x in rows}) == len(rows) == 100
    for x in rows:
        groups[x["family"]].append(x)
        assert len({g["ref"] for g in x["groups"]}) == len(x["groups"])
        hits = []
        for group in x["groups"]:
            signals = set(group["direct"])
            assert not signals.intersection(group["negated"] + group["quoted"])
            if not signals and not group["quoted"] and not group["negated"]:
                signals.add("NO_CONTENT")
            hits.append(rule(signals))
        hit = min(hits, key=lambda h: (ORDER.index(h["action"]), h["rank"]))
        assert (hit["id"], hit["action"]) == (x["rule"], x["action"]), x["id"]
        assert (
            (x["role"] == "RISK_CONTROL")
            == (x["variant"] == 5)
            == (x["action"] == "PAUSE")
        )
        assert not x["independent_review"] and x["split"] == "DEV_ONLY"
    assert len(groups) == 20
    assert Counter(r["action"] for r in rows) == {
        "NO_MATCH": 40,
        "VERIFY": 28,
        "INSUFFICIENT": 12,
        "PAUSE": 20,
    }
    for rows_in_group in groups.values():
        assert sorted(x["variant"] for x in rows_in_group) == [1, 2, 3, 4, 5]
        assert len({x["rule"] for x in rows_in_group if x["variant"] < 5}) == 1


def check_blind(items, splits, votes):
    assert len(items) == len(splits) == len(votes) == 16
    item_index = {x["id"]: x for x in items}
    assert set(item_index) == {s["item"] for s in splits} == {v["item"] for v in votes}
    assert {s["partition"] for s in splits} == {"DEV_SIM", "PILOT_SIM", "LOCK_SIM"}
    seen = {}
    for s in splits:
        item = item_index[s["item"]]
        assert set(item) == {"id", "prompt", "channel"}
        assert s["synthetic"] and s["allowed_use"] == "DRY_RUN_ONLY"
        encoded = json.dumps(
            item, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
        assert hashlib.sha256(encoded).hexdigest() == s["input_sha256"]
        for k in ("person_group", "source_group", "variant_group", "input_sha256"):
            assert seen.setdefault((k, s[k]), s["partition"]) == s["partition"], (
                k,
                s["item"],
            )
        normalized = " ".join(item["prompt"].casefold().split())
        assert (
            seen.setdefault(("payload", normalized), s["partition"]) == s["partition"]
        )
    assert sum(v["first"] != v["second"] for v in votes) == 3
    for key in ("person_group", "source_group", "variant_group"):
        assert sorted(Counter(s[key] for s in splits).values()) == [2] * 8
    for v in votes:
        assert v["simulation"] and not v["independent_review"] and not v["reportable"]
        assert (v["arbiter"] is None) == (v["first"] == v["second"])
        assert v["reference"] == (v["arbiter"] or v["first"])


def classify(x, bucket):
    if x["consent"] == "WITHDRAW":
        return "CONSENT_WITHDRAWN", "ERASE"
    if x["consent"] != "YES":
        return "NO_CONSENT", "DROP"
    if not x["clean"]:
        return "UNSAFE_INPUT", "DROP"
    if x["lookup"] != "MISS":
        return {
            "MATCH": ("ALREADY_COVERED", "LOCAL"),
            "HINT": ("NEEDS_EVIDENCE", "CLARIFY"),
            "REVOKED": ("WITHDRAWN_SOURCE", "REVIEW_RIGHTS"),
            "NO_RIGHTS": ("RIGHTS_DENIED", "REVIEW_RIGHTS"),
            "QUARANTINE": ("SOURCE_ON_HOLD", "REVIEW_RIGHTS"),
            "EXPIRED": ("STALE_SOURCE", "REVIEW_RIGHTS"),
            "ERROR": ("LOOKUP_FAILURE", "REPAIR"),
        }[x["lookup"]]
    if x["evidence"] != "ENOUGH":
        return {
            "UNKNOWN": ("NEEDS_EVIDENCE", "CLARIFY"),
            "OUTSIDE": ("OUT_OF_SCOPE", "LOCAL"),
            "LOCAL_ENOUGH": ("TEMPLATE_SUFFICIENT", "LOCAL"),
        }[x["evidence"]]
    return "MISSING_CARD", "DUPLICATE" if x["token"] in bucket else "QUEUE"


def check_gap(rows, queue):
    assert len(rows) == 27 and len(queue) == 6
    # Fixtures all simulate one fixed 30-day window on R7.
    assert all(s["window_days"] == 30 and s["release"] == "TEST_R7" for s in queue)
    buckets = defaultdict(set)
    for i, x in enumerate(rows, 1):
        assert x["id"] == f"G_{i:02}"
        people = buckets[x["topic"]]
        why, route = classify(x, people)
        assert (why, route, route == "QUEUE") == (
            x["reason"],
            x["route"],
            x["stored"],
        ), x["id"]
        assert not x["auto_publish"]
        if route == "QUEUE":
            people.add(x["token"])
        elif route == "ERASE":
            assert x["token"] in people
            people.remove(x["token"])
        for snap in queue:
            if snap["through"] != i:
                continue
            topic = snap["topic"]
            n = len(buckets[topic])
            assert n == snap["unique_inputs"] and snap["threshold"] == 5
            assert (snap["status"] == "SUPPRESSED") == (n < 5)
            assert snap["candidate"] == (
                {"SCREEN": "K35", "TRANSLATION": "K33"}[topic] if n >= 5 else None
            )
    assert {(s["through"], s["topic"]) for s in queue} == {
        (5, "SCREEN"),
        (8, "SCREEN"),
        (13, "TRANSLATION"),
        (14, "TRANSLATION"),
        (27, "SCREEN"),
        (27, "TRANSLATION"),
    }


def run_review(db, index, rule, rejects):
    check_register(db, index)
    check_kb(db, index, rule)
    check_benign(db["benign"], rule)
    check_blind(db["blind_inputs"], db["split_manifest"], db["mock_ratings"])
    check_gap(db["gap_intake"], db["gap_queue"])
    # Each injected defect must stop the corresponding check.
    mutations = [
        ("benign", 0, {"action": "PAUSE"}),
        ("benign", 4, {"role": "BENIGN"}),
        ("blind_inputs", 0, {"prompt": "changed"}),
        ("split_manifest", 0, {"partition": "LOCK_SIM"}),
        ("mock_ratings", 1, {"arbiter": None}),
        ("gap_intake", 23, {"stored": True}),
        ("gap_intake", 7, {"route": "QUEUE"}),
        ("gap_queue", 3, {"candidate": "K33"}),
        ("card_probes", 1, {"eligible": True}),
        ("kb_pairs", 0, {"after": ["K07"]}),
        ("review_register", 0, {"display_rights": True}),
        ("review_register", 22, {"families": ["ONE"]}),
    ]
    for name, pos, updates in mutations:
        temp = dict(db)
        temp[name] = deepcopy(db[name])
        temp[name][pos].update(updates)
        try:
            if name == "benign":
                check_benign(temp[name], rule)
            elif name.startswith("gap"):
                check_gap(temp["gap_intake"], temp["gap_queue"])
            elif name in {"kb_pairs", "card_probes"}:
                check_kb(temp, index, rule)
            elif name == "review_register":
                check_register(temp, index)
            else:
                check_blind(
                    temp["blind_inputs"], temp["split_manifest"], temp["mock_ratings"]
                )
        except AssertionError:
            continue
        raise AssertionError((name, pos, "did not catch mutation"))
    for name, field, invalid in [
        ("benign", "split", "HOLDOUT"),
        ("blind_inputs", "action", "VERIFY"),
        ("split_manifest", "synthetic", False),
        ("mock_ratings", "reportable", True),
        ("review_register", "publish", True),
        ("gap_intake", "raw_text", "not_allowed"),
        ("gap_queue", "auto_publish", True),
        ("kb_pairs", "external_calls", 1),
        ("card_probes", "grant", "LIVE"),
    ]:
        rejects(name, dict(db[name][0], **{field: invalid}))
    print(
        "R8: 40 draft cards, 162 probes, 20 paired replays, 80 benign + 20 controls, "
        "16 simulated ratings, 27 gap events, 6 snapshots, 21 negative checks"
    )
