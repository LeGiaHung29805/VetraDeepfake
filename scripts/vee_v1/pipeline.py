"""Candidate sets for comparisons. Neither challenge answers nor card IDs enter prompts."""

import math
import re
import time
import unicodedata
from collections import defaultdict

from backend.app.vee.guide_search import BM25, Search, fuse, rank, roll_up, scope_reason
from backend.app.vee.guide_v1 import split_documents
from scripts.vee_v1.data import load_catalog, read_questions, require_complete

MODES = ("bm25", "dense", "rrf", "sentence", "local", "hybrid", "faq")
GATED = ("local", "hybrid", "faq")


def words(value):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", value).casefold())


def dot(left, right):
    if hasattr(math, "sumprod"):
        return math.sumprod(left, right)
    return math.fsum(a * b for a, b in zip(left, right, strict=True))


def cosines(query, rows):
    return {key: dot(query, vector) for key, vector in rows.items()}


class Trial:
    def __init__(self, embeddings):
        self.catalog = load_catalog()
        require_complete(self.catalog)
        self.vec = embeddings
        self.parts = {
            m: split_documents(self.catalog, m)
            for m in ("topic", "section", "sentence")
        }
        self.bm = BM25({seg.key: words(seg.text) for seg in self.parts["section"]})
        self.search = Search(self.catalog)
        # A separate FAQ arm uses development-only example questions. Leave
        # the current question out when calibrating on that same partition.
        self.support = {
            q["id"]: q["gold"][0] if q["gold"] else None
            for q in read_questions()
            if q["split"] == "dev"
        }

    def example_scores(self, key, scores, query):
        scores_by_id = defaultdict(float)
        for reference, target in self.support.items():
            if reference == key:
                continue
            v = dot(query, self.vec["query"][reference])
            scores_by_id[target] = max(scores_by_id[target], v)
        # A hard negative with a higher similarity than any training example
        # for a section weakens its score. No cut-off is tuned on challenge.
        negative = scores_by_id[None]
        return {
            k: 0.65 * s
            + 0.35 * scores_by_id[k]
            - 0.55 * max(0, negative - scores_by_id[k])
            for k, s in scores.items()
        }

    def measure(self, key, text):
        start = time.perf_counter_ns()
        query = self.vec["query"][key]
        timing = {}
        out = {}
        raw = {}

        def add(name, scores):
            nonlocal start
            now = time.perf_counter_ns()
            timing[name] = (now - start) / 1e6
            out[name] = scores
            start = now

        add("bm25", self.bm.search(words(text)))
        raw["section"] = cosines(query, self.vec["section"])
        add("dense", raw["section"])
        add("rrf", fuse(out["bm25"], out["dense"]))
        timing["rrf"] += timing["dense"] + timing["bm25"]
        raw["sentence"] = cosines(query, self.vec["sentence"])
        add("sentence", roll_up(raw["sentence"]))
        raw["topic"] = cosines(query, self.vec["topic"])
        timing["topic"] = (time.perf_counter_ns() - start) / 1e6
        start = time.perf_counter_ns()
        add("local", self.search.local(text))
        add("hybrid", self.search.hybrid(text, out["dense"]))
        timing["hybrid"] += timing["dense"]
        add("faq", self.example_scores(key, out["hybrid"], query))
        timing["faq"] += timing["hybrid"]
        return {
            "id": key,
            "scope": scope_reason(text),
            "times": timing,
            "scores": out,
            "chunks": {k: rank(v)[:3] for k, v in raw.items()},
        }
