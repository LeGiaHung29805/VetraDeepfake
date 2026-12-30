"""Compare local checks using sealed proposals through DB05 or FC18.

No client, provider or clock. The age of a request or a proposed schema change
cannot turn a missing/late reply into a new observation.
"""

import json

from .vee_context import owner_fields, owner_history, owner_plan
from .vee_context.evidence007 import gate, study
from .vee_context.owner_provider import checked_sources
from .vee_context.pairs import digest, read, require
from .vee_context.retrieve import cosine


def _verify(item, candidate, dense, *, read_only):
    """A guard may reject an entire proposal. It cannot edit or supply IDs."""
    cards = {c.topic: c for c in item.pool}
    short = gate.shortlist(item, gate.order(item, dense))
    opts = study.refs(short)
    proposal = candidate["proposal"]
    require(
        candidate["candidates"] == [c.topic for c in opts.values()]
        and set(proposal) <= set(candidate["candidates"]),
        "RANK_CHANGED",
    )
    proposed = tuple(cards[key] for key in proposal)
    if read_only:
        prior, verdict = owner_fields.current(item, dense, proposed)
        require(
            prior == owner_fields.checked(item, dense, proposed)[1],
            "OLD_GUARD_CHANGED",
        )
    else:
        _, verdict = owner_fields.checked(item, dense, proposed)
    if verdict.topics:
        visible = checked_sources(proposed, gate.render(item, verdict, item.policy))
        require(
            set(verdict.topics) == set(proposal)
            and {s.reference for s in visible} == {c.key for c in proposed},
            "BAD_OFFLINE_PROOF",
        )
    if read_only:
        # V9 changes only the local check, not what was sent to the model.
        return set(verdict.topics), ""
    request = json.loads(owner_fields.message(item, opts))
    fields = json.loads(request["contents"][0]["parts"][0]["text"])
    ids = request["generationConfig"]["responseJsonSchema"]["properties"]["ids"]
    require(
        fields["question"] == item.row.probe
        and fields["sources"] == {k: c.title for k, c in opts.items()}
        and ids["items"]["enum"] == sorted(opts)
        and ids.get("minItems", 0) == 0
        and ids["maxItems"] in {1, 3},
        "PROMPT_CHANGED",
    )
    return set(verdict.topics), ids["maxItems"]


def _observations(folder, catalog, plan, ledger, *, read_only):
    calls = {(r["data"]["id"], r["step"]): r for r in ledger}

    def vector(key):
        row = calls[key, "EMB"]
        values = read(folder / "vectors" / (row["wire"] + ".json"))
        require(digest(values) == row["data"]["vector"], "BAD_VECTOR")
        return values

    index = {c.topic: vector(c.key) for c in catalog.cards}
    pending = []
    for i, q in enumerate(catalog.questions, 1):
        if (q.ref, "EMB") not in calls:
            continue
        item = catalog.item(q.view_id, q.ref)
        case = read(folder / "cases" / (q.ref + ".json"))
        call = calls.get((q.ref, "G3"))
        maximum = proposed = ""
        accepted = set()
        if call is not None and call["state"] == "SUCCEEDED":
            query = vector(q.ref)
            dense = {c.topic: cosine(query, index[c.topic]) for c in item.pool}
            accepted, maximum = _verify(item, call["data"], dense, read_only=read_only)
            proposed = len(call["data"]["proposal"])
        else:
            require(case["status"] == "FALLBACK", "MISSING_PROPOSAL")
        if case["status"] == "FALLBACK":
            decision = "FALLBACK"
            accepted = set()
        else:
            decision = "GROUNDED" if accepted else "ABSTAIN"
        pending.append(
            (
                q.ref,
                accepted,
                {
                    "case": f"{folder.name.upper()}{i:02}",
                    "observed": case["status"],
                    "proposal_size": proposed,
                    "schema_max_items": maximum,
                    "decision": decision,
                },
            )
        )
    labels = read(folder / "referee" / "gold.json")
    require(digest(labels) == plan["gold"], "LABEL_DRIFT")
    for code, accepted, row in pending:
        yield row | {
            "expected_sources": len(labels[code]),
            "delivered_exact": int(
                row["decision"] != "FALLBACK" and accepted == set(labels[code])
            ),
        }


def rows(*, read_only=False):
    """Keep each post-hoc review frozen at its last known observation."""
    stop = owner_history.TIMELINE_PIN if read_only else owner_history.TIMEOUT_PIN
    for name, pin, seal, groups in owner_history.STUDIES:
        home = owner_plan.HOME / name
        fetch = (
            owner_history._archive
            if (home / "closed.json").exists()
            else owner_history._stopped
        )
        for key, (catalog, plan, ledger) in zip(
            groups, fetch(home, pin, seal, groups), strict=True
        ):
            if len(ledger) > 18:
                yield from _observations(
                    home / key, catalog, plan, ledger, read_only=read_only
                )
        if pin == stop:
            return
    raise ValueError("MISSING_STUDY")
