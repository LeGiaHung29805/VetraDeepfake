"""Pure projection for one small synthetic lab. No annotations or raw case text."""

from dataclasses import dataclass
from functools import partial

from backend.app.vee.guide_search import scope_reason

from .corpus import chunks, eligible, inventory
from .generation import aliases, explain_data, flex_input, grounded, pack_data, reasoned
from .pairs import blind, digest, exact, require
from .provider import embedding, generation, validate_g1, wire_id
from .retrieve import (
    document,
    make_query,
    pack,
    requirements,
    reranked,
    rewrite,
    search_text,
)

# Separate calibration vocabulary. No use of held-out correct answers.
DEV = (
    (
        "Tôi muốn biết biểu tượng nào báo đang chiếu trên máy thực hành.",
        ("screen", "done"),
        "indicator_after",
    ),
    (
        "Cho xem chỗ ghi người nhận học bổng trong bài tập.",
        ("pay", "preparing"),
        "recipient",
    ),
    (
        "Xem phiên bản của phần mềm thực hành vừa cài như thế nào?",
        ("install", "done"),
        "setup_done",
    ),
    ("Mục chọn màu nền cho bảng tin giao dịch ở chỗ nào?", ("pay", "done"), None),
)
MODES = ("K0", "K1", "K2")


@dataclass(frozen=True)
class Call:
    step: str
    body: bytes
    validate: object
    key: str

    @property
    def wire(self):
        return wire_id(self.step, self.body)


def vector(text):
    return Call("EMB", embedding(text), lambda v: v, digest(text))


def documents(mode):
    cards = inventory()
    require(all(c.permit("embed") for c in cards), "DENIED")
    return [document(t, s) for _, t, s in chunks(cards, mode)]


def query_vectors(queries):
    return [vector(search_text(q)) for q in queries]


def authorizations(record, case):
    """Local yes/no gates only. Never import KB text, a real transcript or a gold label."""
    exact(record, {"ref", "turns", "withdrawn"})
    require(
        len(record["turns"]) == 2
        and isinstance(record["withdrawn"], list)
        and all(x in {c.family for c in inventory()} for x in record["withdrawn"]),
        "INVALID_ARM",
    )
    # Check equality with the committed synthetic lesson. Do not build prompts from HTTP.
    for index, frame in enumerate(record["turns"]):
        require(blind(frame, "G1") == case["frames"][index], "FRAME_MISMATCH")
    proof = case["proof"]
    action = case["after"]["action"]
    if action == "PAUSE":
        return "pause"
    if action != "VERIFY":
        return "rule" if action == "NO_MATCH" else "ambiguous"
    if record["withdrawn"]:
        return "revoked"
    if (
        proof.get("no_card") is True
        and proof.get("lookup") == "NO_CARD"
        and proof.get("eligibility") == "ELIGIBLE"
    ):
        return "miss"
    if proof.get("lookup") or proof.get("no_card") or proof.get("eligibility"):
        return "error"
    return "lookup"


def project(record, case):
    route = authorizations(record, case)
    frame = record["turns"][1]
    text = frame["utterance"]
    codes = {
        t["question"]: t["current"]
        for t in frame["targets"]
        if t["current"] is not None
    }
    signals = []
    if codes.get("Q13") in {"TRANSFER", "OTHER_PAY"}:
        signals.append("pay")
    if codes.get("Q14") == "YES":
        signals.append("install")
    if codes.get("Q15") == "YES":
        signals.append("screen")
    if codes.get("Q10") in {"SAME", "UNREACHABLE"}:
        signals.extend(["pay", codes["Q10"].lower()])
    if route == "miss":
        return {"route": "miss", "signals": signals, "no_card": True}
    if "thời tiết" in text.lower():
        route = "outside"
    if route != "lookup":
        return {"route": route}
    if len(signals) != 1:
        return {"route": "ambiguous"}
    stage = {
        None: "unspecified",
        "NOT_STARTED": "before",
        "PREPARING": "preparing",
        "DONE": "done",
    }
    op = {"install": "INSTALL_REQUEST", "screen": "SCREEN_REQUEST", "pay": "PAY"}[
        signals[0]
    ]
    if any(t["question"] == "Q11" and t["operation"] != op for t in frame["targets"]):
        return {"route": "ambiguous"}
    progress = codes.get("Q11")
    if progress not in stage:
        return {"route": "ambiguous"}
    signals.append(stage[progress])
    legal = eligible(inventory(), signals, record["withdrawn"])
    query = make_query({"probe": text, "signals": signals})
    if scope_reason(text) != "OK":
        return {"route": "scope", "legal": legal, "query": query, "signals": signals}
    return {"route": "lookup", "signals": signals, "query": query, "legal": legal}


def understand(frame):
    return Call(
        "G1", generation("G1", frame), lambda x: validate_g1(x, frame), digest(frame)
    )


def rewrite_call(query):
    data = {"query": query["Q1"], "ideas": query["codes"]}

    def validate(value):
        rewrite(value, query)
        return value["ids"]

    return Call("G2", generation("G2", data), validate, digest(data))


def variants(query):
    return [
        rewrite(
            {"ids": [c["id"] for c in query["codes"] if optional or c["required"]]},
            query,
        )
        for optional in (False, True)
    ]


def rank_call(query, cards):
    refs = aliases(cards)
    require(
        2 <= len(refs) <= 5 and all(c.permit("generate") for c in cards), "INVALID_RANK"
    )
    data = {
        "query": query,
        "items": [
            {"id": k, "title": v.title, "condition": v.context, "claim": v.lines[0]}
            for k, v in refs.items()
        ],
    }

    def validate(value):
        return [refs[k].key for k in reranked(value, refs)]

    return Call("G3", generation("G3", data), validate, digest(data))


def cited_call(view, ordered):
    needed = requirements(view["query"]["Q0"], view["legal"])
    bundle = pack(ordered[:3], needed)
    if not bundle:
        return None
    refs = aliases(bundle)
    data = pack_data(view["query"]["Q1"], refs)
    check = partial(
        grounded, refs=refs, needed=needed, denied=set(), signals=view["signals"]
    )
    return Call("G4a", generation("G4a", data), check, digest(data))


def explain_call(view):
    payload = flex_input(view)
    data = explain_data(payload)
    return Call(
        "G4b", generation("G4b", data), partial(reasoned, payload=payload), digest(data)
    )


def registry(rows, views):
    """Finite superset of allowable alternatives. A registration alone never issues a call."""
    for mode in MODES:
        yield from (vector(d) for d in documents(mode))
    yield from query_vectors([text for text, _, _ in DEV])
    for item, view in zip(rows, views, strict=True):
        yield from (understand(frame) for frame in item["turns"])
        if view["route"] == "miss":
            yield explain_call(view)
        if view["route"] != "lookup":
            continue
        legal = view["legal"]
        query = view["query"]
        yield from query_vectors([query["Q0"], query["Q1"], *variants(query)])
        yield rewrite_call(query)
        require(len(legal) <= 5, "UNREGISTERED_POOL")
        if len(legal) >= 2:
            yield rank_call(query["Q1"], legal)
        if call := cited_call(view, legal):
            yield call
