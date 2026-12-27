"""Additional reading for cases where a source did not load from the local network.

These links do not change a passage, its eligibility, provider payload or benchmark.
A revoked required source can never be replaced by an additional reading.
"""

import datetime as dt
from urllib.parse import urlsplit

from scripts.vee_v1.data import read_pinned

PIN = "9a57cc3e859095c3efaabd34d297410946eba4bcbcf67944d30731ffb2073698"


class Reading:
    def __init__(self, catalog):
        data = read_pinned("references.json", PIN)
        self.checked = data["checked_on"]
        self.expires = data["expires_on"]
        self.extra = data["additional"]
        self.unconfirmed = set(data["unconfirmed"])
        self.core = catalog
        if (
            self.checked != catalog.data["checked_on"]
            or self.expires != catalog.data["expires_on"]
            or data["status"] != catalog.data["review"]
            or data["access"] != "BROWSER_GET_200"
            or not self.unconfirmed <= catalog.sources.keys()
            or self.extra.keys() & catalog.sources.keys()
        ):
            raise ValueError("REFERENCE_SCOPE_CHANGED")
        urls = {s["url"] for s in catalog.sources.values()}
        self.by_card = {k: [] for k in catalog.cards}
        for ref, item in self.extra.items():
            url = urlsplit(item["url"])
            if (
                not ref.isalpha()
                or not ref.isupper()
                or url.scheme != "https"
                or not url.hostname
                or not url.path
                or url.username
                or url.password
                or url.port
                or not item["sections"]
                or item["url"] in urls
                or not set(item["sections"]) <= catalog.cards.keys()
            ):
                raise ValueError("INVALID_ADDITIONAL_SOURCE")
            urls.add(item["url"])
            for k in item["sections"]:
                self.by_card[k].append(ref)

    def attach(self, response, blocked, day=None):
        """Only annotate freshly rendered content. Never access browser input or the Web."""
        item = response.get("answer")
        if not item:
            return response
        key = item["id"]
        if not self.core.available(key, blocked, day):
            return {"status": "UNAVAILABLE"}
        original = self.core.cards[key]["refs"]
        if item["sources"] != [self.core.sources[k] for k in original]:
            return {"status": "UNAVAILABLE"}
        fresh = (
            dt.date.fromisoformat(self.checked)
            <= (day or dt.datetime.now(dt.UTC).date())
            < dt.date.fromisoformat(self.expires)
        )
        main = [
            {
                **self.core.sources[k],
                "primary": True,
                "accessible": k not in self.unconfirmed,
            }
            for k in original
        ]
        extra = [
            {
                **{
                    f: self.extra[k][f]
                    for f in ("publisher", "title", "url", "locator")
                },
                "primary": False,
                "accessible": True,
            }
            for k in self.by_card[key]
            if fresh and k not in blocked
        ]
        links = sorted(
            main + extra, key=lambda r: (not r["accessible"], not r["primary"])
        )
        return {**response, "answer": {**item, "sources": links}}
