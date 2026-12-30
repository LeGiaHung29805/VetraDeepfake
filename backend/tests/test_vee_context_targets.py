"""All reviewed questions have explicit dependencies, including self-opened issues."""

from dataclasses import replace

import pytest

from backend.app.vee import context_questions as targets
from backend.app.vee.bundle import load_bundle
from backend.app.vee.session import Issue


def test_every_pinned_question_has_checked_dependencies():
    rows = {row["id"]: row for row in load_bundle().questions}
    assert rows.keys() == targets.CONTEXT_TARGETS
    for qid, row in rows.items():
        issue = Issue(0, "A", qid, row["mode"] == "ACTIVE", "PAY" if qid == "Q11" else None)
        groups = targets.requirements(row, issue)
        if qid == "Q07":
            assert not groups
        elif qid == "Q11":
            assert groups == (("PAY",),)
            assert "PARTIAL" not in [
                o["code"] for o in targets.question_for_issue(rows, issue)["options"]
            ]
            with pytest.raises(ValueError):
                targets.requirements(row, replace(issue, operation=None))
        elif qid == "Q04":
            assert ("PAY",) in groups
        elif qid == "Q10":
            assert tuple(row["any"]) in groups
        else:
            assert all((key,) in groups for key in row["all"])
        with pytest.raises(ValueError):
            targets.requirements(row, replace(issue, question_id="Q99"))
