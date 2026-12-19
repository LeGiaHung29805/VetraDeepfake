"""Registered, bounded connector interface. This adapter never opens a URL."""

import re
import unicodedata
from dataclasses import dataclass

from ..storage.transactions import Problem

PII = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?<!\w)(?:\+?\d[\s.-]?){6,15}(?!\w)")


def redact(text):
    return PII.sub("[ĐÃ LƯỢC]", unicodedata.normalize("NFC", text))


@dataclass(frozen=True)
class Document:
    external_id: str
    title: str
    text: str


class FixtureFeed:
    host = "fixtures.vetra.invalid"

    def fetch(self, cursor):
        if cursor not in (None, "catalog-v1"):
            raise Problem(422, "INVALID_CURSOR")
        return [
            Document(
                "K05",
                "K05 · Xác minh giao dịch lần đầu",
                "Khi bị thúc giục trong giao dịch đầu tiên, hãy dừng và gọi lại qua kênh đã xác minh.",
            )
        ], "catalog-v1"


FEEDS = {"fixture-guidance-v1": FixtureFeed()}


def adapter(feed):
    if feed not in FEEDS:
        raise Problem(422, "CONNECTOR_NOT_REGISTERED")
    return FEEDS[feed]
