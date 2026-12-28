"""C04/C05 pilot control plane. No oracle labels are consulted during execution."""

import os
import sqlite3
from collections import Counter
from pathlib import Path

from .corpus import GRANTS, UNTIL, eligible, inventory
from .ledger import Journal, Stop
from .lesson import (
    DEV,
    MODES,
    cited_call,
    documents,
    explain_call,
    project,
    rank_call,
    registry,
    rewrite_call,
    understand,
    vector,
)
from .pairs import (
    NAME,
    ROOT,
    digest,
    exclusive,
    historical,
    implementation,
    previous_runs,
    read,
    require,
    rights,
    validate_rows,
)
from .provider import DIM, SCHEMA, SYSTEM, TARIFF, VERSIONS, Gate, reserve
from .report import receipts
from .retrieve import calibrate, order, requirements, rewrite, scores, search_text, top

GEN_MAX = 74
EMB_MAX = 68
# List-price accounting only. The actual spending limit in the manifest must be zero.
LIST_HOLD = 500_000
# Priority is fixed before any LIVE response. Complete both arms before moving across pairs.
FIRST = (0, 8)
LATER = (1, 2, 3, 6, 4, 5, 7, 9, 10, 11)
REWRITE = (2, 3, 4, 5, 12, 13, 0, 1)


def source_data(name):
    from .run import resolve

    require(bool(NAME.fullmatch(name)), "WRONG_SOURCE")
    folder = ROOT / "runs" / name
    plan, m, rows = resolve(folder)
    require(
        m["lane"] == "local" and m["status"] == "PILOT" and len(rows) == 12,
        "NOT_A_PILOT",
    )
    done = read(folder / "completed.json")
    require(
        done["release"] == plan["digest"]
        and done["receipt"] == digest(read(folder / "predictions.json")["episodes"]),
        "INCOMPLETE_RECEIPT",
    )
    cases = receipts(rows, m, folder)
    return (
        m,
        rows,
        cases,
        {"run": name, "receipt": digest(done), "manifest": plan["digest"]},
    )


def corpus_pin():
    return digest([c.frozen() for c in inventory()])


def quota_parent(version):
    """Only the exact, recorded accounting upgrade can continue an old lab plan."""
    upgrade = read(Path(__file__).with_name("quota-release.json"))
    if (
        version == upgrade["after"]
        and upgrade["before"]
        == "582cd0836b2744a12b0ddd4b325795cd93e3b5081d98c0c6ab79c1468c4e1bdc"
    ):
        return upgrade["before"]
    return None


def config(version=None):
    return digest(
        [
            TARIFF,
            SCHEMA,
            SYSTEM,
            VERSIONS,
            DIM,
            DEV,
            FIRST,
            LATER,
            REWRITE,
            LIST_HOLD,
            "utf8-v1",
            "free-only-v1",
            "nfc-bigram",
            "max-child",
            "rrf60-depth10",
            version or implementation(),
        ]
    )


def prepare(rows, source):
    local, stories, cases, pin = source_data(source)
    require([item["ref"] for item in rows] == list(cases), "UNBLINDED_ORDER")
    views = [project(r, cases[r["ref"]]) for r in rows]
    return local, stories, pin, views


def freeze(rows, *, source, directory):
    """Freeze approved, independently authored synthetic text and its finite wire variants."""
    require(
        Path(directory).resolve().is_relative_to(ROOT.resolve())
        and not directory.exists(),
        "WRONG_ROOT",
    )
    local, stories, pin, views = prepare(rows, source)
    dev = [
        {"groups": [f"dev-{i}"], "family": f"cal-{i}", "split": "dev", "text": q}
        for i, (q, _, _) in enumerate(DEV)
    ]
    validate_rows(stories, [*historical(), *dev])
    policy = {
        "synthetic": True,
        "origin": "ORIGINAL_SYNTHETIC",
        "grants": sorted(GRANTS),
        "provider": "gemini",
        "expires": UNTIL.isoformat(),
        "revision": "atelier-original-v1",
    }
    manifest = {
        **local,
        "lane": "gemini",
        "source": pin,
        "inputs": digest(rows),
        "config": config(),
        "rights": policy,
        "budget": 0,
        "corpus": corpus_pin(),
        "generation": GEN_MAX,
        "embedding": EMB_MAX,
        "allow": sorted({c.wire for c in registry(rows, views)}),
    }
    estimate(rows, manifest)
    exclusive(directory / "inputs.json", rows)
    exclusive(directory / "manifest.json", manifest)
    return manifest


def estimate(rows, m):
    for purpose in GRANTS:
        rights(m["rights"], purpose)
    version = implementation()
    parent = quota_parent(version) if m["config"] != config(version) else None
    require(
        m["config"] == config(parent or version)
        and m["corpus"] == corpus_pin()
        and digest(rows) == m["inputs"],
        "INPUT_CHANGE",
    )
    require(
        m["budget"] == 0 and m["generation"] == GEN_MAX and m["embedding"] == EMB_MAX,
        "FREE_ONLY",
    )
    require(m["lane"] == "gemini" and set(m["rights"]["grants"]) == GRANTS, "DENIED")
    local, _, pin, views = prepare(rows, m["source"]["run"])
    require(
        m["source"] == pin
        and all(
            m[k] == local[k]
            for k in ("release", "gold", "rating", "kappa", "status", "previous")
        ),
        "WRONG_SOURCE",
    )
    calls = {c.wire: c for c in registry(rows, views)}
    require(m["allow"] == sorted(calls), "UNREGISTERED_REQUEST")
    hold = sum(reserve(c.step, c.body) for c in calls.values())
    require(hold <= LIST_HOLD, "VALUATION_LIMIT")
    logical = Counter(c.step for c in calls.values())
    require(sum(logical.values()) - logical["EMB"] <= GEN_MAX, "TOO_MANY_TASKS")
    base = {
        q
        for view in views
        if view["route"] == "lookup"
        for q in (view["query"]["Q0"], view["query"]["Q1"])
    }
    upper = (
        len({doc for k in MODES for doc in documents(k)})
        + len(DEV)
        + len(base)
        + len(REWRITE)
    )
    require(upper <= EMB_MAX, "TOO_MANY_TASKS")
    return {
        "network": "gemini",
        "access": "FREE",
        "authorized_usd": 0,
        "list_upper_micro_usd": hold,
        "count_including_alternatives": dict(logical),
        "unique_embedding_upper": upper,
        "max_generation": GEN_MAX,
        "daily_generation": 20,
        "arms": len(rows),
        "versions": VERSIONS,
    }


def ledger(run, m):
    return Journal(
        ROOT,
        run=run,
        pin=digest(m),
        budget=LIST_HOLD,
        generation=m["generation"],
        embedding=m["embedding"],
    )


def status_lab(name):
    # Do not create or migrate a database to observe a plan.
    db = (ROOT / "outbox.sqlite3").resolve()
    if not db.exists():
        return {"sent": 0}
    conn = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    try:
        row = conn.execute("SELECT halt FROM runs WHERE run=?", (name,)).fetchone()
        steps = list(
            conn.execute(
                "SELECT step,state,count(*) FROM calls WHERE run=? GROUP BY step,state",
                (name,),
            )
        )
        present = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='project_usage'"
        ).fetchone()
        snapshots = []
        if present:
            snapshots = [
                dict(
                    zip(["day", "generation", "embedding", "watermark"], t, strict=True)
                )
                for t in conn.execute(
                    "SELECT day,generation,embedding,watermark FROM project_usage WHERE run=? ORDER BY day",
                    (name,),
                )
            ]
        return {
            "project_usage": snapshots,
            "sent": sum(x[2] for x in steps),
            "breakdown": steps,
            "halt": row[0] if row else None,
        }
    finally:
        conn.close()


def dev_cutoffs(mode, vectors):
    pool = {}
    for text, signals, truth in DEV:
        cards = eligible(inventory(), signals)
        acceptable = {c.key for c in cards if c.topic == truth}
        require(bool(acceptable) == bool(truth), "INVALID_DEV")
        priority = {c.key: c.priority for c in cards}
        for method, raw in scores(cards, mode, text, vectors).items():
            pool.setdefault(method, []).append((top(raw, priority), acceptable))
    return {key: calibrate(data) for key, data in pool.items() if len(data) == len(DEV)}


def eligible_for_rerank(view, vectors):
    if view["route"] != "lookup":
        return [], False
    query = view["query"]
    legal = view["legal"]
    priority = {c.key: c.priority for c in legal}
    indexed = {c.key: c for c in legal}
    raw = scores(legal, "K0", query["Q1"], vectors).get("R4", {})
    ranked = [indexed[k] for k in order(raw, priority)[:5]]
    needs = requirements(query["Q0"], legal)
    # Structural sufficiency only. Neither the expected answer nor the referee is available.
    allowed = (
        len(ranked) >= 2
        and needs
        and needs <= {c.topic for c in ranked}
        and {c.topic for c in ranked[: len(needs)]} != needs
    )
    return ranked, bool(allowed)


def routes(rows, views, vectors):
    def g1(pairs):
        for pair in pairs:
            for arm in (2 * pair, 2 * pair + 1):
                for n, frame in enumerate(rows[arm]["turns"]):
                    yield arm, n, understand(frame)

    def cite(indexes):
        for idx in indexes:
            if idx >= len(views) or views[idx]["route"] != "lookup":
                continue
            ranked, _ = eligible_for_rerank(views[idx], vectors)
            if call := cited_call(views[idx], ranked):
                yield idx, 1, call

    def g2(indexes):
        for idx in indexes:
            if views[idx]["route"] == "lookup":
                yield idx, 1, rewrite_call(views[idx]["query"])

    yield from g1(FIRST)
    yield from cite(range(6))
    for i, v in enumerate(views):
        if v["route"] == "miss":
            yield i, 1, explain_call(v)
    yield from g2(REWRITE[:2])
    yield from cite(range(6, len(rows)))
    yield from g2(REWRITE[2:4])
    for i, v in enumerate(views):
        ranked, allowed = eligible_for_rerank(v, vectors)
        if allowed:
            yield i, 1, rank_call(v["query"]["Q1"], ranked)
    yield from g1(LATER[:2])
    yield from g2(REWRITE[4:])
    yield from g1(LATER[2:])


def feature_texts(views):
    yield from ((m, d) for m in MODES for d in documents(m))
    yield from (("dev", search_text(q)) for q, _, _ in DEV)
    for kind in ("Q1", "Q0"):
        for view in views:
            if view["route"] == "lookup":
                yield kind, search_text(view["query"][kind])


def write_once(path, payload):
    if path.is_file():
        require(read(path) == payload, "RECEIPT_MISMATCH")
    else:
        exclusive(path, payload)


def execute_lab(rows, m, folder):
    """Reconstruct the same task graph on resume. Never reissue a terminal wire."""
    from .run import state

    estimate(rows, m)
    pin = digest(m)
    require(os.getenv("VETRA_CONTEXT_APPROVED_MANIFEST") == pin, "UNAPPROVED_MANIFEST")
    local, _, _, views = prepare(rows, m["source"]["run"])
    release = ROOT / state(folder)["path"]
    code = implementation()

    proof_dir = ROOT / "runs" / m["source"]["run"]
    episodes = read(proof_dir / "predictions.json")["episodes"]

    def live():
        return (
            release.is_file()
            and read(release) == m
            and digest(read(release.with_name("inputs.json"))) == m["inputs"]
            and corpus_pin() == m["corpus"]
            and implementation() == code
            and digest(episodes) == read(proof_dir / "completed.json")["receipt"]
            and all(
                digest(read(proof_dir / (k + ".json"))) == v
                for k, v in episodes.items()
            )
            and all(
                card.permit("embed") and card.permit("generate") for card in inventory()
            )
            and not (release.parent / "revoked").exists()
            and not (folder / "revoked").exists()
            and not (ROOT / "STOP").exists()
            and not (ROOT / "runs" / m["source"]["run"] / "revoked").exists()
            and digest(read(ROOT / "runs" / m["source"]["run"] / "completed.json"))
            == m["source"]["receipt"]
        )

    vectors = {}
    links = {}
    seen = set()
    with ledger(folder.name, m) as db:
        gate = Gate(db, m["rights"], m["allow"], live)

        def send(call, identity):
            # The run pin commits all arm IDs and verified aliases, even for a reused Q0 vector.
            task = gate.task(call.step, call.body, identity)
            fresh = db.row(task) is None
            receipt = gate.send(call.step, call.body, identity, call.validate)
            require(
                receipt["wire"] == call.wire
                and receipt["state"]
                in {"SUCCEEDED", "FAILED", "REJECTED", "UNKNOWN_SENT"},
                "CORRUPT_OUTBOX",
            )
            if fresh:
                status = db.status()
                print(
                    call.step,
                    status["generation"],
                    status["embedding"],
                    receipt["state"],
                    receipt["data"].get("error", ""),
                    flush=True,
                )
            # A transport/configuration failure must not consume the next example.
            if fresh and receipt["state"] == "FAILED":
                raise Stop("PROVIDER_STOP")
            return receipt

        def embed(text):
            if text in seen:
                return
            seen.add(text)
            call = vector(text)
            receipt = send(call, ["embedding", call.key])
            if receipt["state"] == "SUCCEEDED":
                vectors[text] = receipt["data"]["value"]
            elif (
                receipt["state"] == "REJECTED"
                and receipt["data"].get("error") == "MODEL_DRIFT"
            ):
                raise Stop("INVALID_EMBEDDING")

        # Freeze the lossless projection and calibrate on dev before processing pilot queries.
        order_text = list(feature_texts(views))
        for kind, text in order_text:
            if kind not in {"Q0", "Q1"}:
                embed(text)
        thresholds = {mode: dev_cutoffs(mode, vectors) for mode in MODES}
        write_once(
            folder / "cutoffs.json",
            {"pin": pin, "dev": digest(DEV), "values": thresholds},
        )
        for kind, text in order_text:
            if kind in {"Q0", "Q1"}:
                embed(text)
        for idx, turn, call in routes(rows, views, vectors):
            ref = rows[idx]["ref"]
            r = send(call, [ref, turn, call.step, call.key])
            links.setdefault(ref, {})[call.step + str(turn)] = r["task"]
            if call.step == "G2" and r["state"] == "SUCCEEDED":
                q2 = rewrite({"ids": r["data"]["value"]}, views[idx]["query"])
                embed(search_text(q2))
        require(live() and m["previous"] == digest(previous_runs()), "HISTORY_CHANGED")
        result = {
            "pin": pin,
            "tasks": links,
            "cutoffs": digest(thresholds),
            "calls": digest(db.rows()),
            "local": digest(local),
        }
        write_once(folder / "delivery.json", result)
        return result


def lab_report(rows, m, folder):
    """Offline reconstruction only. A stopped run remains reportable."""
    from .measure import evaluate

    require(
        not (ROOT / "STOP").exists() and not (folder / "revoked").exists(), "REVOKED"
    )
    from .run import state

    require(
        not (ROOT / state(folder)["path"]).parent.joinpath("revoked").exists()
        and not (ROOT / "runs" / m["source"]["run"] / "revoked").exists(),
        "REVOKED",
    )
    estimate(rows, m)
    require((ROOT / "outbox.sqlite3").is_file(), "NOT_STARTED")
    with ledger(folder.name, m) as db:
        trials = db.rows()
        require(db.settings()["halt"] != "REVOKED", "REVOKED")
        if (folder / "completed.json").exists():
            delivery = read(folder / "delivery.json")
            require(
                digest(delivery) == read(folder / "completed.json")["receipt"]
                and delivery["calls"] == digest(trials),
                "INCOMPLETE_RECEIPT",
            )
        result = evaluate(rows, m, folder, trials)
        if snapshots := db.usage_history():
            result["quota"] = {
                "runner": implementation(),
                "observations": snapshots,
            }
        return result
