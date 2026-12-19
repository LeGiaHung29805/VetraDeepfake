"""Compatibility entry point for 009 callers; use the single 007 state machine."""

from ..feedback_review.cases import transition as review_transition


def transition(c, a, rid, expected, key, *, outcome=None, reason=None):
    return review_transition(c, a, rid, expected, key, outcome=outcome, reason=reason)["version"]
