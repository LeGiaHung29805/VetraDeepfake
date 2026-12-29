"""One grant, one immutable manifest. Never accept client text or replay a reservation."""

import os
from getpass import getpass
from time import monotonic, sleep

from backend.app.vee.gemini import ContextGemini

from ..latency.loopback import Local
from ..latency.runtime import LITE, Transport
from ..ledger import Journal
from ..pairs import digest, exclusive, read, require
from ..provider import EMBED, check_model, decode
from .engine import Runner, trial
from .study import HOME, inputs, manifest, permit


def run(name, pin):
    require(
        not os.getenv("CI")
        and os.getenv("VETRA_CONTEXT_LAB") == "1"
        and os.getenv("VETRA_GUARD_CREDIT") == "1"
        and os.getenv("VETRA_CONTEXT_APPROVED_MANIFEST") == pin,
        "DISABLED",
    )
    require(name == "quartz", "UNKNOWN_RELEASE")
    root = HOME / name
    plan = read(root / "plan.json")
    require(
        not any(
            (root / p).exists()
            for p in ("started.json", "outbox.sqlite3", "closed.json")
        ),
        "SEALED",
    )
    require(digest(plan) == pin == digest(manifest(name)), "PLAN_DRIFT")
    require(
        plan["budget"] == 175000
        and plan["history"]["count"] == 5668
        and plan["generation"] == 117
        and plan["embedding"] == 171,
        "SCOPE_DRIFT",
    )
    permit(root, "embed")
    permit(root, "generate")
    kb, waves = inputs(name)
    key = getpass("Credential (hidden) ").strip()
    os.environ["GEMINI_API_KEY"] = key
    embed = ContextGemini()
    lite = Transport(key)
    del key
    try:
        card = decode(embed.request(EMBED), 65536)
        check_model(EMBED, card)
        metadata = {EMBED: digest(card), LITE: lite.metadata(LITE)}
        from .audit import MODEL_METADATA

        require(metadata == MODEL_METADATA, "MODEL_CHANGED")
        exclusive(root / "started.json", {"pin": pin, "metadata": metadata})
        with (
            Journal(
                root,
                run=plan["run"],
                pin=pin,
                budget=plan["budget"],
                generation=plan["generation"],
                embedding=plan["embedding"],
            ) as book,
            Local() as server,
        ):
            runner = Runner(root, plan, book, embed, lite)
            gap = plan["spacing_ms"]
            # Space the one-time index separately from the timed client queries.
            for doc in kb:
                runner.build((doc,), server.io)
                sleep(gap["index"] / 1000)
            require(len(runner.index) == 54, "INDEX_DRIFT")
            print("index", book.status(), flush=True)
            arms = ["v2", "accents", "guarded"]
            rows = []
            last = None
            for wave, items in enumerate(waves, 1):
                if wave > 1:
                    lite.close()
                    sleep(gap["wave"] / 1000)
                for i, item in enumerate(items):
                    if item.state == "ok":
                        if last is not None:
                            sleep(max(0, gap["queries"] / 1000 - (monotonic() - last)))
                        last = monotonic()
                    order = arms[i % 3 :] + arms[: i % 3]
                    row = {"ref": item.ref, "wave": wave, "first": order[0]}
                    for arm in order:
                        row[arm] = trial(server, runner, kb, item, arm)
                    for field in ("action", "policy", "rule", "lookup"):
                        require(len({row[k][field] for k in arms}) == 1, "V2_CHANGED")
                    exclusive(root / "results" / (item.ref + ".json"), row)
                    rows.append(row)
                    if (i + 1) % 5 == 0 or i == len(items) - 1:
                        print(wave, i + 1, book.status(), flush=True)
                    status = book.status()
                    require(
                        not status["halt"] and not status["states"].get("UNKNOWN_SENT"),
                        "HALT",
                    )
            exclusive(
                root / "closed.json",
                {"pin": pin, "receipts": digest(book.rows()), "results": digest(rows)},
            )
    finally:
        lite.close()
