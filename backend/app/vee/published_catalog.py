"""The approved pilot keeps its card vocabulary and prose aligned with R8."""

from functools import lru_cache

from .bundle import freeze, read_rows

PILOT = ("K35", "K39")
MODULE = "005-agent-knowledge-base"


@lru_cache(maxsize=1)
def catalog():
    cards = {
        row["id"]: {
            key: row[key]
            for key in (
                "id",
                "version",
                "title",
                "guidance",
                "requires",
                "blocks",
                "sources",
                "actions",
                "priority",
            )
        }
        for row in read_rows(MODULE, "cards")
        if row["id"] in PILOT
    }
    source_ids = {sid for card in cards.values() for sid in card["sources"]}
    sources = {
        row["id"]: {key: row[key] for key in ("id", "publisher", "title", "locator")}
        for row in read_rows(MODULE, "sources")
        if row["id"] in source_ids
    }
    if set(cards) != set(PILOT) or set(sources) != source_ids:
        raise ValueError("Incomplete first-batch catalog")
    return freeze(cards), freeze(sources)


def plain(value):
    from collections.abc import Mapping

    if isinstance(value, Mapping):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return list(map(plain, value))
    return value
