"""One pre-assigned catalogue per practice interface, separate from labels."""

from dataclasses import dataclass

from ..paired007.experiment import Input
from ..paired007.experiment import project as original
from ..pairs import require
from .gate import SourceCard


@dataclass(frozen=True)
class Question(Input):
    view_id: str


@dataclass(frozen=True, kw_only=True)
class Passage(SourceCard):
    view_id: str


def project(row, kb):
    """Retain the V2 session, actions and policy for all arms in the same view."""
    if not isinstance(row, Question):
        require(not any(isinstance(c, Passage) for c in kb), "MISSING_VIEW")
        return original(row, kb)
    require(
        type(row.view_id) is str
        and row.view_id.strip()
        and row.work == "screen"
        and all(isinstance(c, Passage) for c in kb),
        "INVALID_VIEW",
    )
    chosen = tuple(c for c in kb if c.view_id == row.view_id)
    require(
        len(chosen)
        == len({c.aspect for c in chosen})
        == len({c.topic for c in chosen})
        == 6
        and all(c.work == row.work and c.stages == {row.stage} for c in chosen),
        "INVALID_VIEW",
    )
    return original(row, chosen)
