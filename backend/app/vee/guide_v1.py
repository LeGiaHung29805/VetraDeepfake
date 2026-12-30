"""Read-only V1 education. No case access, decision, user storage or networking."""

import datetime as dt
import json
import math
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from urllib.parse import urlsplit


def normalize(text):
    folded = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return " ".join(
        re.findall(
            r"[a-z0-9]+", "".join(char for char in folded if not unicodedata.combining(char))
        )
    )


def ensure_vector(values):
    if (
        not isinstance(values, list)
        or len(values) != 768
        or any(type(v) not in (int, float) or not math.isfinite(v) for v in values)
    ):
        raise ValueError("INVALID_EMBEDDING")
    length = math.hypot(*values)
    if length < 1e-10 or not math.isfinite(length):
        raise ValueError("INVALID_NORM")
    return tuple(v / length for v in values)


def parse_selection(raw, count):
    """0 means abstain. Allow one JSON field and no model prose."""
    if not isinstance(raw, str) or len(raw) > 96:
        return None
    try:
        value = json.loads(raw, object_pairs_hook=lambda pairs: tuple(pairs))
    except (ValueError, RecursionError):
        return None
    if type(value) is not tuple or len(value) != 1 or value[0][0] != "choice":
        return None
    choice = value[0][1]
    return choice if type(choice) is int and 0 <= choice <= count else None


class Catalog:
    """The caller pins the complete release, including the outbound URL allowlist."""

    def __init__(self, data):
        if (
            data["scope"] != "V1_LOCAL_EDUCATION"
            or data["owner_sessions"] is not False
            or data["external_source_text"] is not False
            or data["review"] != "AI_SCREENED_LOCAL_ONLY"
        ):
            raise ValueError("RIGHTS")
        self.data = data
        self.cards, self.sources = data["cards"], data["sources"]
        self.start = dt.date.fromisoformat(data["checked_on"])
        self.end = dt.date.fromisoformat(data["expires_on"])
        if self.end <= self.start or not self.cards or not self.sources:
            raise ValueError("INVALID_RELEASE")
        for name, source in self.sources.items():
            url = urlsplit(source["url"])
            if (
                not name.isalpha()
                or not all(source.get(k) for k in ("title", "publisher", "locator"))
                or url.scheme != "https"
                or not url.hostname
                or not url.path
                or url.username
                or url.password
                or url.port
                or url.hostname == "localhost"
            ):
                raise ValueError("INVALID_SOURCE")
        for key, card in self.cards.items():
            if (
                not re.fullmatch("[a-z]+", key)
                or not card["title"]
                or not card["topic"]
                or not card["aliases"]
                or not card["refs"]
                or len(set(card["refs"])) != len(card["refs"])
                or not set(card["refs"]) <= self.sources.keys()
                or len(card["steps"]) != 2
                or len(set(card["steps"])) != 2
                or any(not t.strip() or not t.endswith(".") for t in card["steps"])
            ):
                raise ValueError("INVALID_GUIDANCE")

    def available(self, key, denied, today=None):
        day = today or dt.datetime.now(dt.UTC).date()
        return (
            self.start <= day < self.end
            and key in self.cards
            and key not in denied
            and set(self.cards[key]["refs"]).isdisjoint(denied)
        )

    def render(self, key, denied, today=None):
        if not self.available(key, denied, today):
            return None
        card = self.cards[key]
        return {
            "id": key,
            "topic": card["topic"],
            "title": card["title"],
            "steps": list(card["steps"]),
            "sources": [dict(self.sources[ref]) for ref in card["refs"]],
            "release": self.data["version"],
        }


@dataclass(frozen=True)
class Chunk:
    key: str
    ids: tuple[str, ...]
    text: str


def split_documents(catalog, method, denied=frozenset()):
    """Compare broad topic, coherent situation, and individual sentence retrieval.

    References and aliases stay on the machine. A sentence is only an index entry.
    The renderer always goes back to the two linked sentences of the same section.
    """
    parts = []
    grouped = defaultdict(dict)
    for key, card in catalog.cards.items():
        if not catalog.available(key, denied):
            continue
        title = card["title"]
        body = " ".join(card["steps"])
        if method == "topic":
            grouped[card["topic"]][key] = title + ". " + body
        elif method == "section":
            parts.append(Chunk(key, (key,), f"title: {title} | text: {body}"))
        elif method == "sentence":
            for i, step in enumerate(card["steps"]):
                parts.append(Chunk(f"{key}.{i}", (key,), f"title: {title} | text: {step}"))
        else:
            raise ValueError("INVALID_CHUNKING")
    for title, sections in grouped.items():
        text = f"title: {title} | text: " + "\n".join(sections.values())
        parts.append(Chunk(f"topic.{len(parts)}", tuple(sections), text))
    if any(len(part.text) > 1800 or "https://" in part.text for part in parts):
        raise ValueError("INVALID_TEXT")
    return parts
