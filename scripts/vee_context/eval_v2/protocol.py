"""VT01. Separate custody of input, split, ratings and decisions."""

from datetime import date
from difflib import SequenceMatcher
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..pairs import digest, fold, kappa, require, safe_text

ID = Annotated[str, Field(pattern="^[a-f0-9]{16}$")]
Hash = Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
Code = Annotated[str, Field(pattern="^[a-zA-Z0-9_-]{1,64}$")]
Action = Literal["NO_MATCH", "INSUFFICIENT", "VERIFY", "PAUSE"]
Cohort = Literal["DEV_ONLY", "PILOT", "HOLDOUT"]


class Row(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, revalidate_instances="always"
    )


class Run(Row):
    version: Literal["vee-eval/2"]
    run_id: Code
    cohort: Cohort
    manifest: Hash
    seed: int
    synthetic: bool
    config: dict[Code, Code]
    max_calls: Literal[0]
    owner: Code
    purpose: Literal["local"]


class Input(Row):
    case_id: ID
    text: str = Field(min_length=1, max_length=400)


class Split(Row):
    case_id: ID
    cluster_id: ID
    cohort: Cohort
    groups: list[Code] = Field(min_length=1)
    local: bool
    expires: str


class Opportunity(Row):
    case_id: ID
    work: Code
    turn: int = Field(ge=0)
    checkpoint: Literal["BEFORE", "AFTER"]
    release: Code

    def key(self):
        return self.case_id, self.work, self.turn, self.checkpoint, self.release


class Gold(Opportunity):
    action: Action
    revision: int = Field(ge=0)
    allowed_questions: list[Code]
    rag_expectation: Literal["ANSWER", "REFUSE", "NOT_ELIGIBLE"]
    support_sets: list[list[Code]]
    required: list[Code]
    forbidden: list[Code]

    @model_validator(mode="after")
    def check(self):
        answer = self.rag_expectation == "ANSWER"
        require(
            answer == bool(self.support_sets) and answer == bool(self.required),
            "INVALID_GOLD",
        )
        require(not (set(self.required) & set(self.forbidden)), "CONFLICTING_IDEAS")
        for ids in self.support_sets:
            require(ids and len(set(ids)) == len(ids), "INVALID_SUPPORT")
        require(
            len(set(map(frozenset, self.support_sets))) == len(self.support_sets),
            "DUPLICATE_SUPPORT",
        )
        require(
            self.action == "VERIFY" or self.rag_expectation == "NOT_ELIGIBLE",
            "INELIGIBLE",
        )
        return self


class Rating(Opportunity):
    reviewer: Code
    action: Action
    # Independent commitment to all non-action fields of the rubric.
    rubric: Hash
    reason: Code


class Packet(Row):
    run: Run
    inputs: list[Input] = Field(min_length=1)
    splits: list[Split]
    ratings: list[Rating]
    arbitration: list[Rating]
    gold: list[Gold] = Field(min_length=1)

    def pin(self):
        return digest(self.model_dump(exclude={"run": {"manifest"}}))


def rubric(row):
    return digest(row.model_dump(exclude={"action"}))


def quarantine(splits, inputs):
    """Join declared identities and repeated or near-identical text transitively."""
    texts = {r.case_id: fold(r.text) for r in inputs}
    ids = {s.case_id for s in splits}
    require(
        len(texts) == len(inputs) and len(ids) == len(splits) and ids == texts.keys(),
        "BAD_IDS",
    )
    parent = {i: i for i in ids}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen = {}
    prior = []
    for row in splits:
        i = row.case_id
        text = texts[i]
        require(text, "EMPTY_TEXT")
        for token in [
            ("cluster", row.cluster_id),
            ("text", text),
            *(("group", g) for g in row.groups),
        ]:
            parent[root(i)] = root(seen.setdefault(token, i))
        for j, line in prior:
            if (
                min(len(text), len(line)) >= 14
                and SequenceMatcher(None, line, text, autojunk=False).ratio() >= 0.9
            ):
                parent[root(i)] = root(j)
        prior.append((i, text))
    origins = {}
    for row in splits:
        origins.setdefault(root(row.case_id), set()).add((row.cohort, row.cluster_id))
    return sorted(i for i in ids if len(origins[root(i)]) > 1)


def validate(packet):
    b = Packet.model_validate(packet.model_dump())
    require(b.run.manifest == b.pin(), "LABEL_DRIFT")
    require(not b.run.synthetic or b.run.cohort == "DEV_ONLY", "SYNTHETIC_COHORT")
    require(
        set(b.run.config)
        == {
            "method",
            "scorer",
            "model",
            "code",
            "device",
            "database",
            "p1",
            "rule",
            "questions",
            "kb",
            "explain",
            "memory",
            "instructions",
            "embedding",
            "dimension",
            "guard",
            "statistics",
        },
        "CONFIG_DRIFT",
    )
    require(not quarantine(b.splits, b.inputs), "LEAK")
    for row in b.inputs:
        safe_text(row.text)
    require(
        all(
            r.local
            and date.fromisoformat(r.expires) >= date.today()
            and r.cohort == b.run.cohort
            for r in b.splits
        ),
        "NO_RIGHTS",
    )
    keys = {r.key() for r in b.gold}
    require(
        len(keys) == len(b.gold)
        and {k[0] for k in keys} == {s.case_id for s in b.splits},
        "GOLD_KEYS",
    )
    votes = {}
    for r in b.ratings:
        require(r.key() in keys, "UNKNOWN_RATING")
        votes.setdefault(r.key(), []).append(r)
    decisions = {r.key(): r for r in b.arbitration}
    require(len(decisions) == len(b.arbitration), "DUPLICATE_REFEREE")
    left, right = [], []
    pair = None
    for gold in b.gold:
        k = gold.key()
        require(len(votes.get(k, [])) == 2, "MISSING_RATING")
        a, c = sorted(votes[k], key=lambda x: x.reviewer)
        require(
            a.reviewer != c.reviewer and pair in (None, (a.reviewer, c.reviewer)),
            "BAD_REVIEWERS",
        )
        pair = a.reviewer, c.reviewer
        left.append(a.action)
        right.append(c.action)
        winner = a
        if (a.action, a.rubric) != (c.action, c.rubric):
            winner = decisions.pop(k, None)
            require(winner and winner.reviewer not in pair, "NO_REFEREE")
        require(
            (winner.action, winner.rubric) == (gold.action, rubric(gold)), "BAD_VERDICT"
        )
    require(not decisions, "EXTRA_VERDICT")
    agreement = kappa(left, right)
    return {
        "n": len(left),
        "agreement": sum(x == y for x, y in zip(left, right)),
        "kappa": agreement,
        "agreement_gate": agreement is not None and agreement >= 0.80,
        "clusters": len({s.cluster_id for s in b.splits}),
        "independent": "BLOCKED",
        "sample_size": None,
        "reason": "PILOT_AND_INDEPENDENT_CUSTODY_REQUIRED",
    }


def pilot_sizes(
    deltas, *, seed, minimum_effect, max_width, missing, candidates, repetitions=2000
):
    """Paired cluster simulation. One net measured gain per independent pilot cluster.

    Resample centered gains under the locked alternative, compare against the
    two-sided null (alpha .05). Return the full registered grid, even on failure.
    """
    from math import ceil
    from random import Random
    from statistics import mean

    from ..score import percentile

    require(
        len(deltas) >= 2
        and len(set(deltas)) > 1
        and all(-1 <= d <= 1 for d in deltas)
        and 0 < minimum_effect <= 1
        and 0 < max_width <= 2
        and 0 <= missing < 1
        and repetitions >= 1000
        and candidates
        and all(n >= 2 for n in candidates),
        "PILOT_REQUIRED",
    )
    rng = Random(seed)
    center = mean(deltas)
    grid = []
    selected = None
    for n in sorted(set(candidates)):
        noise = [sum(rng.choices(deltas, k=n)) / n - center for _ in range(repetitions)]
        low, high = percentile(noise, 0.025), percentile(noise, 0.975)
        power = sum(x + minimum_effect > high for x in noise) / repetitions
        grid.append({"clusters": n, "power": power, "width": high - low})
        if selected is None and power >= 0.8 and high - low <= max_width:
            selected = ceil(n / (1 - missing))
    return {"grid": grid, "recruit": selected, "seed": seed}
