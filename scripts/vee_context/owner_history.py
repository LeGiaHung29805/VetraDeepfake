"""Closed L11 reference set. Only read the sealed metadata and receipts."""

from .latency.report import receipts
from .pairs import check_groups, digest, fingerprint, read, require

MANIFEST = "c751e320f905aa05d36210a8a814653511d426b864ab74e64dfcbff412fbb5da"
CLOSURE = "cda7933a134ee221be001f2d5e00db52a1e8dbcf03e75205e9fd786ddf7f06e4"
# Per-call rounding, retaining all holds on HTTP 503 and unresolved sends.
SPENT = 84651
RELEASES = ("a", "b", "c")
CONFIRM_GROUPS = ("d", "e", "f")
CONFIRM_PIN = "5b662db1552eb818bf56a8a0de40249453a92dbad279ecc19f416b78490c0dae"
CONFIRM_SEAL = "1eefe8a4c01b66a6699856c3092ab89fa8b78677c5324da62aa50efa0c9fc35c"
VALIDATION_GROUPS = ("g", "h", "i")
VALIDATION_PIN = "1b237ce0dbe10dc2df00b0e3e5a248b1a901d77526d3c235169d498dc7e49d5b"
VALIDATION_SEAL = "dd68f6d9284ac9a1e91066acd28304e5a726f7b721276697050b582765f80cb1"
LOCATION_GROUPS = ("u", "v", "w")
LOCATION_PIN = "9e51c12928d1be6d99b11c2944709ae2c6b7abb51844c8f4adf57ecdb39a9515"
LOCATION_SEAL = "abc5a2e76356b8065f0749c417845e6f36cb78524e796d7fb95991edcd74493a"
COMPACT_GROUPS = ("x", "y", "z")
COMPACT_PIN = "3a92dd28766a13f8517a609ef597d39441b45349469db517e206c1fc7970349d"
COMPACT_SEAL = "14a7839f55da0cf03a9ce916306b46527c179dd97298800648d7bb7162e5b8ac"
STOPPED_PIN = "6d6acc7ccb96985416e67e0b89c3e0b62e823c0af3c63a13c99cda0234166d16"
STOPPED_SEAL = "568f8bd8b9e288e74945400627ef4a03fe8e22175d7f5466b11899aabaa1d043"
STOPPED = ("verified", STOPPED_PIN, STOPPED_SEAL, ("r", "s", "t"))
PARTIAL_PIN = "b7cf8b5c7a5132481698b1add54f15fdc6a123c412ff1f9b82d67bb8371adf33"
PARTIAL_SEAL = "6003e6e409e2224e1bb0ed79a82892036e350be015654f21041356b5007c0f8e"
PARTIAL = ("measured", PARTIAL_PIN, PARTIAL_SEAL, ("j", "k", "n"))
ATTESTED_GROUPS = ("aa", "ab", "ac")
ATTESTED_PIN = "860ea2b4f13e76d42427a62cc31c157bc433601d0246e9d021f84378a24870fe"
ATTESTED_SEAL = "4027f77ebc6f3af94490dfab3a9b604eebc164c207c1cc5e9e5905814e7eb00c"
LIMIT_PIN = "cbb6d79e58e196f8394b2e123118d160a6b20ad7ece5b275e63dfc4cbef525b4"
LIMIT_SEAL = "46a007d12dbdc6bd154b870597c89accba8dfafba53b8b13d77388908ac6cd61"
LIMITED = ("fields", LIMIT_PIN, LIMIT_SEAL, ("ba", "bb", "bc"))
OUTAGE_PIN = "249c8e77bcb3ab150573cce09f1131e7f05923e22479c13e30c707abde2029ce"
OUTAGE_SEAL = "6667e7b785ba1cc46efcbb11e96f22194b2082e1a0ab38c5fee15122e84b200e"
OUTAGE = ("concise", OUTAGE_PIN, OUTAGE_SEAL, ("ca", "cb", "cc"))
TIMEOUT_PIN = "ba6da215ffc006093bd36bfeedebfc826b621379246108a40073e688aa9e8410"
TIMEOUT_SEALS = (
    "8d0b053d9f11db78b5fdd508c01f1bda8619c2b2410cfd9bb57c59005ace6a97",
    "4743d69c68e61463abcff738dc43c5c0725e069ccf0a634f7a595960cacf5511",
)
TIMEOUT_SEAL = "29481808e7907ed84e5e683cb6c1abe0dffa71d908d9b32d26ce4d29277a4d2d"
TIMEOUT = ("screen-fields", TIMEOUT_PIN, TIMEOUT_SEAL, ("da", "db", "dc"))
INVITER_GROUPS = ("ea", "eb", "ec")
INVITER_PIN = "007ba160193ee5a523baf1c16e21e3fb14f403de1a5cea503ef7afcc0c851b58"
INVITER_SEAL = "b0d44d99baa612fa6ccef8a5f57118a1cb93a58d08f57a0398f78c4293b71cbb"
TIMELINE_GROUPS = ("fa", "fb", "fc")
TIMELINE_PIN = "5e738d024465014f24dab8f824c883c6f4feca99ddd7d5cee1d4a1f1025f3f8d"
TIMELINE_SEAL = "2ae6fb154c6e574a4256836cb2a1b3756a87652e3fb2d10cdf3a9be6c19f5f71"
STUDIES = (
    ("next", MANIFEST, CLOSURE, RELEASES),
    ("confirmation", CONFIRM_PIN, CONFIRM_SEAL, CONFIRM_GROUPS),
    ("validation", VALIDATION_PIN, VALIDATION_SEAL, VALIDATION_GROUPS),
    ("locations", LOCATION_PIN, LOCATION_SEAL, LOCATION_GROUPS),
    ("compact", COMPACT_PIN, COMPACT_SEAL, COMPACT_GROUPS),
    STOPPED,
    PARTIAL,
    ("attested", ATTESTED_PIN, ATTESTED_SEAL, ATTESTED_GROUPS),
    LIMITED,
    OUTAGE,
    TIMEOUT,
    ("inviter", INVITER_PIN, INVITER_SEAL, INVITER_GROUPS),
    ("timeline", TIMELINE_PIN, TIMELINE_SEAL, TIMELINE_GROUPS),
)


# This plan had no credential or outbox. Its directory name was reserved by 007.
UNSENT_PIN = "4cdacb9c1aca0a271cb9e366c3bf585e95eb2e1fb5eba9e601832109b0a7fb60"


# Metadata GET timed out before creating the first window or reserving a call.
METADATA_ONLY_PIN = "e66feb5b6e140dc7cb1f9ede76bf9aa56313f106ac12d2d837cc3eb2bd549799"


def ensure_open(pin):
    require(
        pin not in {UNSENT_PIN, METADATA_ONLY_PIN}
        and all(pin != study[1] for study in STUDIES),
        "CLOSED_COHORT",
    )


def _interrupted_embedding(folder, plan, i, seal_hash):
    """The first window finished. The second stopped at an unmetered embedding."""
    closed = read(folder / "closed.json")
    ledger = receipts(folder, plan["run"])
    require(
        digest(TIMEOUT_SEALS) == seal_hash
        and read(folder / "started.json")["pin"] == digest(plan)
        and digest(closed) == TIMEOUT_SEALS[i]
        and closed["adapter"] == "GEMINI"
        and closed["cases"] == (18, 5)[i]
        and digest(ledger) == closed["receipts"]
        and len(ledger) == (54, 27)[i]
        and not closed["outbox"]["halt"]
        and closed["outbox"]["held"] == (0, 106)[i]
        and all(
            r["state"] == "SUCCEEDED" and r["paid"] is not None
            for r in ledger[: len(ledger) - i]
        ),
        "STOPPED_CHANGED",
    )
    if i:
        last = ledger[-1]
        require(
            last["state"] == "UNKNOWN_SENT"
            and last["step"] == "EMB"
            and last["data"]["error"] == "TIMEOUT"
            and last["paid"] is None
            and last["hold"] == closed["outbox"]["held"],
            "STOPPED_CHANGED",
        )
    return ledger


def _stopped(root, pin, seal_hash, groups):
    """Block interrupted studies including unsent plans and alternate wires."""
    from .owner_plan import Catalog

    top = read(root / "series.json")
    require(
        digest(top) == pin
        and read(root / "started.json") == {"pin": pin}
        and not (root / "closed.json").exists(),
        "STOPPED_CHANGED",
    )
    for i, wave in enumerate(groups):
        folder = root / wave
        plan = read(folder / "plan.json")
        require(digest(plan) == top["pins"][wave], "STOPPED_CHANGED")
        partial = i == 0 and pin in {PARTIAL_PIN, LIMIT_PIN}
        ledger = []
        interrupted = pin == TIMEOUT_PIN and i < 2
        if not partial and not interrupted:
            require(
                not (folder / "closed.json").exists()
                and not (folder / "cases").exists(),
                "STOPPED_CHANGED",
            )
        if interrupted:
            ledger = _interrupted_embedding(folder, plan, i, seal_hash)
        elif partial:
            closed = read(folder / "closed.json")
            ledger = receipts(folder, plan["run"])
            failed = [r for r in ledger if r["state"] != "SUCCEEDED"]
            require(
                read(folder / "started.json")["pin"] == top["pins"][wave]
                and digest(closed) == seal_hash
                and digest(ledger) == closed["receipts"]
                and closed["cases"] == 18
                and len(ledger) == 54
                and all(r["step"] == "G3" and r["state"] == "REJECTED" for r in failed)
                and (
                    (
                        pin == PARTIAL_PIN
                        and len(failed) == 1
                        and failed[0]["data"]["error"] == "HTTP_503"
                        and failed[0]["paid"] is None
                        and failed[0]["hold"] == closed["outbox"]["held"] > 0
                    )
                    or (
                        pin == LIMIT_PIN
                        and len(failed) == 2
                        and all(
                            r["data"]["error"] == "INCOMPLETE" and r["paid"] is not None
                            for r in failed
                        )
                        and closed["outbox"]["held"] == 0
                    )
                ),
                "STOPPED_CHANGED",
            )
        elif i == 0:
            started = read(folder / "started.json")
            ledger = receipts(folder, plan["run"])
            require(
                started["pin"] == top["pins"][wave]
                and digest({"pin": pin, "started": started, "ledger": ledger})
                == seal_hash
                and [r["state"] for r in ledger]
                == ["SUCCEEDED"] * (0 if pin == OUTAGE_PIN else 3) + ["REJECTED"]
                and all(r["step"] == "EMB" for r in ledger)
                and all(r["paid"] is not None for r in ledger[:-1])
                and ledger[-1]["data"]["error"] == "HTTP_503"
                and ledger[-1]["paid"] is None
                and ledger[-1]["hold"] > 0,
                "STOPPED_CHANGED",
            )
        else:
            require(
                not (folder / "started.json").exists()
                and not (folder / "outbox.sqlite3").exists(),
                "STOPPED_CHANGED",
            )
        yield (
            Catalog(read(folder / "catalog.json"), expected=plan["catalog"]),
            plan,
            ledger,
        )


def _archive(root, pin, seal_hash, groups):
    from .owner_plan import Catalog

    top = read(root / "series.json")
    closed = read(root / "closed.json")
    require(
        digest(top) == pin
        and digest(closed) == seal_hash
        and closed["pin"] == pin
        and read(root / "started.json") == {"pin": pin},
        "SERIES_CHANGED",
    )
    for wave, seal in zip(groups, closed["windows"], strict=True):
        folder = root / wave
        plan = read(folder / "plan.json")
        end = read(folder / "closed.json")
        require(
            digest(plan) == top["pins"][wave]
            and digest(end) == seal
            and end["cases"] == 18
            and end["adapter"] == "GEMINI"
            and not end["outbox"]["halt"]
            and not end["outbox"]["held"],
            "PARENT_CHANGED",
        )
        ledger = receipts(folder, plan["run"])
        require(
            len(ledger) == 54
            and digest(ledger) == end["receipts"]
            and all(
                r["state"] == "SUCCEEDED" and r["paid"] is not None for r in ledger
            ),
            "PARENT_INCOMPLETE",
        )
        yield (
            Catalog(read(folder / "catalog.json"), expected=plan["catalog"]),
            plan,
            ledger,
        )


def extend(root, catalog, previous, history):
    texts = []
    old_topics = set()
    titles = set()
    interfaces = set()
    codes = set()
    wires = set(previous)
    reserved = set()
    spent = 0
    sent_count = 0
    for name, pin, seal, groups in STUDIES:
        interruptions = {
            STOPPED_PIN: 4,
            PARTIAL_PIN: 54,
            LIMIT_PIN: 54,
            OUTAGE_PIN: 1,
            TIMEOUT_PIN: 81,
        }
        fetch = _stopped if pin in interruptions else _archive
        sent_count += interruptions.get(pin, 162)
        for old, plan, ledger in fetch(root / name, pin, seal, groups):
            spent += sum(
                r["paid"] if r["paid"] is not None else r["hold"] for r in ledger
            )
            wires.update(r["wire"] for r in ledger)
            reserved.update(w for opts in plan["allow"].values() for w in opts)
            interfaces.update(fingerprint(v) for v in old.interfaces.values())
            old_topics.update(c.topic for c in old.cards)
            titles.update(fingerprint(c.title) for c in old.cards)
            texts.extend(q.probe for q in old.questions)
            codes.update(q.ref for q in old.questions)
    require(
        len(wires) == len(previous) + sent_count
        and len(reserved) == 432 * len(STUDIES)
        and spent == SPENT,
        "PARENT_CHANGED",
    )
    require(
        old_topics.isdisjoint(c.topic for c in catalog.cards)
        and titles.isdisjoint(fingerprint(c.title) for c in catalog.cards)
        and interfaces.isdisjoint(fingerprint(v) for v in catalog.interfaces.values())
        and codes.isdisjoint(q.ref for q in catalog.questions),
        "SOURCE_REUSE",
    )
    check_groups(
        [{"text": s, "split": "old", "family": "old", "groups": ["old"]} for s in texts]
        + [
            {"text": q.probe, "split": "test", "family": "test", "groups": ["test"]}
            for q in catalog.questions
        ]
    )
    return wires | reserved, {
        "count": len(wires),
        "digest": digest(sorted(wires)),
        "previous_texts": history["previous_texts"] + len(texts),
        "excluded_variants": len(reserved - wires),
        "parent": STUDIES[-1][2],
        "spent": spent,
    }
