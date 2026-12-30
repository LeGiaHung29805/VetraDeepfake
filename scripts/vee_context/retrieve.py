"""Compare rankers on an identical authorized view, separate from Vee's decision."""

import itertools
import math
import re
import unicodedata
from collections import Counter
from time import perf_counter_ns
from types import SimpleNamespace

from backend.app.vee.guide_search import BM25, Search

from .corpus import STAGE, STOP, WORK, chunks
from .pairs import dump, exact, require, safe_text
from .provider import normalized


def cosine(v, w):
    return math.fsum(a * b for a, b in zip(normalized(v), normalized(w), strict=True))


def aggregate(children):
    out = {}
    for key, score in children:
        require(math.isfinite(score), "INVALID_RANK")
        out[key] = max(score, out.get(key, -math.inf))
    return out


def order(scores, priorities):
    return sorted(scores, key=lambda k: (-scores[k], priorities[k], k))


def fuse(left, right, priorities):
    rrf = Counter()
    for scores in (left, right):
        for rank, key in enumerate(order(scores, priorities)[:10], 1):
            rrf[key] += 1 / (60 + rank)
    return dict(rrf)


def pack(cards, required, limit=1200):
    """Conservative upper bound utf8-v1. Never cut a condition or silently lose a claim."""
    result = []
    seen = set()
    for card in cards:
        if not card.permit("local") or not card.permit("generate"):
            return ()
        if card.topic not in required or card.family in seen:
            continue
        seen.add(card.family)
        result.append(card)
        if len(result) == 3:
            break
    if not required or {c.topic for c in result} != set(required):
        return ()
    size = len(dump([[c.key, c.title, c.context, c.lines] for c in result]))
    return tuple(result) if size <= min(1200, limit) else ()


def make_query(frame):
    probe = safe_text(frame["probe"])
    signals = set(frame["signals"])
    works = set(WORK) & signals
    stages = set(STAGE) & signals
    require(
        len(works) == len(stages) == 1
        and not signals & STOP
        and signals <= set(WORK) | set(STAGE) | {"same", "unreachable"}
        and len(signals & {"same", "unreachable"}) <= 1,
        "NO_QUERY",
    )
    work = works.pop()
    stage = stages.pop()
    labels = ["người được yêu cầu", "đề nghị " + WORK[work], STAGE[stage]]
    if stage == "preparing":
        labels.append("chưa thực hiện xong")
    if "same" in signals:
        labels.append("mới hỏi cùng tài khoản")
    if "unreachable" in signals:
        labels.append("chưa liên hệ được")
    labels.append(probe)
    codes = [{"id": f"v{i}", "idea": x, "required": True} for i, x in enumerate(labels)]
    codes.append({"id": "opt", "idea": "trong bài tập", "required": False})
    return {"Q0": probe, "Q1": safe_text(". ".join(labels)), "codes": codes}


def rewrite(value, query):
    exact(value, {"ids"})
    ids = value["ids"]
    must = {c["id"] for c in query["codes"] if c["required"]}
    require(
        isinstance(ids, list)
        and len(ids) == len(set(ids))
        and must <= set(ids) <= {c["id"] for c in query["codes"]},
        "MISSING_CONDITION",
    )
    return safe_text(
        "Tra cứu " + ", ".join(c["idea"] for c in query["codes"] if c["id"] in ids)
    )


def reranked(value, aliases):
    exact(value, {"ids"})
    ids = value["ids"]
    require(
        type(ids) is list
        and len(ids) <= 3
        and len(set(ids)) == len(ids)
        and set(ids) <= set(aliases),
        "INVALID_RANK",
    )
    return ids


def lexical(text):
    # Unlike V1, retain accents, negators and adjacent domain terms.
    words = re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).lower())
    return words + [a + "_" + b for a, b in itertools.pairwise(words)]


def document(title, body):
    return "title: " + safe_text(title) + " | text: " + safe_text(body)


def search_text(query):
    return "task: search result | query: " + safe_text(query)


def scores(cards, mode, text, vectors, *, timings=None):
    """Do not construct postings, K1 children or read vectors for denied parents."""
    start = perf_counter_ns()
    if timings is None:
        timings = {}
    priorities = {c.key: c.priority for c in cards}
    parts = chunks(cards, mode)
    keys = {i: k for i, (k, _, _) in enumerate(parts)}
    split = perf_counter_ns()
    tokens = {i: lexical(t + " " + s) for i, (_, t, s) in enumerate(parts)}
    sparse = BM25(tokens).search(lexical(text))
    r2 = aggregate((keys[i], v) for i, v in sparse.items())
    timings["R2"] = (perf_counter_ns() - start) / 1e6
    result = {"R2": r2}
    next_start = perf_counter_ns()
    # V1 is evaluated on whole parents only, using the original feature weights.
    if mode == "K0":
        catalog = SimpleNamespace(
            cards={
                c.key: {
                    "title": c.title,
                    "aliases": [],
                    "steps": [c.context, *c.sections],
                }
                for c in cards
            },
            available=lambda key, denied: key in priorities and key not in denied,
        )
        search = Search(catalog)
        build = (perf_counter_ns() - next_start) / 1e6
        result["R1"] = search.local(text)
        timings["R1"] = (perf_counter_ns() - next_start) / 1e6
    next_start = perf_counter_ns()
    q = search_text(text)
    documents = [document(t, s) for _, t, s in parts]
    if (
        q in vectors
        and all(k in vectors for k in documents)
        and all(c.permit("embed") for c in cards)
    ):
        r3 = aggregate(
            (keys[i], cosine(vectors[q], vectors[d])) for i, d in enumerate(documents)
        )
        result["R3"] = r3
        elapsed = perf_counter_ns() - next_start
        timings["R3"] = (split - start + elapsed) / 1e6
        next_start = perf_counter_ns()
        result["R4"] = fuse(r2, r3, priorities)
        timings["R4"] = timings["R2"] + (elapsed + perf_counter_ns() - next_start) / 1e6
        if mode == "K0":
            next_start = perf_counter_ns()
            result["R5"] = search.hybrid(text, r3)
            timings["R5"] = (
                build + timings["R3"] + (perf_counter_ns() - next_start) / 1e6
            )
    return result


# Topic constraints are a second, deterministic check on the selected sources.
# They do not feed the retrievers and never infer the user's progress.
ASPECTS = {
    "origin": r"nguồn|xuất xứ|nhà phát hành",
    "status": r"tình trạng|trạng thái|kết quả giao dịch",
    "indicator": r"dấu hiệu|tín hiệu|đang phát|đang chiếu|viền",
    "selection": r"danh sách cửa sổ|phạm vi hình ảnh",
    "recipient": r"người nhận|bên nhận|đối tác",
    "ticket": r"phiếu|mã đặt",
    "history": r"nhật ký|giờ mở|phiên bản",
    "sound": r"loa|âm lượng|âm thanh",
    "feedback": r"nhận xét|góp ý",
    "unknown": r"bảo hành|giá bán|thời tiết|mất bao lâu|chi phí|đổi màu",
}


def requirements(text, legal):
    aspects = {a for a, r in ASPECTS.items() if re.search(r, text.lower())}
    by_aspect = {c.aspect: c.topic for c in legal}
    if not aspects or not aspects <= by_aspect.keys():
        return set()
    return {by_aspect[a] for a in aspects}


def top(scores, priority):
    ranked = order(scores, priority)
    if not ranked:
        return None, 0, 0
    score = scores[ranked[0]]
    return ranked[0], score, score - (scores[ranked[1]] if len(ranked) > 1 else 0)


def choose(stats, threshold):
    winner, score, gap = stats
    if not threshold or not winner or score <= 0 or gap <= 0:
        return None
    return (
        winner if score >= threshold["score"] and gap >= threshold["margin"] else None
    )


def calibrate(dev):
    """Separate dev observations (rank statistics, allowed keys). No pilot labels."""

    def grid(k):
        ordered = sorted(x[k] for x, _ in dev)
        return {ordered[round(q * (len(ordered) - 1))] for q in (0, 0.25, 0.5, 0.75, 1)}

    if not any(truth for _, truth in dev) or not any(not truth for _, truth in dev):
        return None
    best = None
    for score, margin in itertools.product(grid(1), grid(2)):
        cut = {"score": score, "margin": margin}
        offered = [(w, truth) for stats, truth in dev if (w := choose(stats, cut))]
        hit = sum(w in truth for w, truth in offered)
        if (
            not hit
            or hit / len(offered) < 0.95
            or any(not truth for _, truth in offered)
        ):
            continue
        candidate = (hit, hit / len(offered), -score, -margin)
        if best is None or candidate > best:
            best = candidate
    if best is None:
        return None
    return {
        "score": -best[2],
        "margin": -best[3],
        "dev_hits": best[0],
        "dev_n": len(dev),
    }
