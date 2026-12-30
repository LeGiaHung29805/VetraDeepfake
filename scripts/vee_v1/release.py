"""Small, additive extension. Never invalidate or re-embed unchanged passages."""

import os

from backend.app.vee.guide_v1 import Catalog
from scripts.vee_v1.data import CACHE, load_catalog, read_pinned

SUPPLEMENT = "fa3fb52077258e6add77bee7211c60c9c4062798553d78433fbcc6ea7e2e131b"


def current_catalog():
    data = load_catalog().data
    supplement = read_pinned("supplement.json", SUPPLEMENT)
    for table in ("sources", "cards"):
        if set(data[table]).intersection(supplement[table]):
            raise ValueError("OVERLAPPING_RELEASE")
        data[table].update(supplement[table])
    data["version"] = supplement["version"]
    return Catalog(data)


def current_deny():
    """Read the live deny list every time. Permission errors must propagate."""
    from_env = os.environ.get("VETRA_V1_DENY", "").split(",")
    blocked = {item.strip() for item in from_env if item.strip()}
    try:
        blocked.update(item.name for item in (CACHE / "withdrawn").iterdir())
    except FileNotFoundError:
        pass
    return blocked
