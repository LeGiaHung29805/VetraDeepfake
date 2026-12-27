"""Only original, fixed educational material may leave the local machine."""

import json
import os
import re
from pathlib import Path

from backend.app.vee.guide_v1 import Catalog, normalize
from scripts.vee_rag_index import digest

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "artifacts" / "vee-v1"
GUIDE = "0d8bdb6faa7b48709b1baf40dc411949676a3a4fca7a79bf24658db544762e4b"
QUESTIONS = "671ee1b06df2b442af5922af7863d0d675a755a6af74adc3efe2e49de61217d3"


def read_pinned(name, pin):
    data = json.loads((HERE / name).read_text(encoding="utf8"))
    if digest(data) != pin:
        raise ValueError("RELEASE_MISMATCH")
    return data


def load_catalog():
    return Catalog(read_pinned("guide.json", GUIDE))


def read_questions():
    items = read_pinned("queries.json", QUESTIONS)
    seen = set()
    for row in items:
        normalized = normalize(row["text"])
        if (
            not normalized
            or normalized in seen
            or row["split"] not in ("dev", "challenge")
        ):
            raise ValueError("INVALID_QUERY")
        seen.add(normalized)
        row["id"] = "q_" + digest(row["text"])[:12]
    return items


def denied():
    blocked = set(os.environ.get("VETRA_V1_DENY", "").split(","))
    folder = CACHE / "withdrawn"
    if folder.exists():
        if not folder.is_dir():
            raise ValueError("INVALID_DENY_LIST")
        blocked.update(p.name for p in folder.iterdir())
    return blocked - {""}


def require_complete(catalog):
    blocked = denied()
    if any(not catalog.available(key, blocked) for key in catalog.cards):
        raise ValueError("RELEASE_UNAVAILABLE")


def run_dir(label):
    if not re.fullmatch("[a-zA-Z0-9_-]{1,36}", label):
        raise ValueError("INVALID_RUN_LABEL")
    return CACHE / "runs" / label
