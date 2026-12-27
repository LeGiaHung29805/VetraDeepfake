"""Create immutable Gemini shards once. Running offline never creates a network client."""

import argparse
import json
import os
import time
from dataclasses import asdict

from backend.app.vee.gemini import DIM, EMBEDDING, Gemini, ProviderError
from backend.app.vee.guide_v1 import ensure_vector, split_documents
from scripts.vee_rag_index import digest, query_text, save
from scripts.vee_v1.data import (
    CACHE,
    GUIDE,
    QUESTIONS,
    load_catalog,
    read_questions,
    require_complete,
)

BATCH = 48
METHODS = ("topic", "section", "sentence")


def inputs(catalog):
    return {
        **{
            m: {part.key: part.text for part in split_documents(catalog, m)}
            for m in METHODS
        },
        "query": {q["id"]: query_text(q) for q in read_questions()},
    }


def shards():
    catalog = load_catalog()
    require_complete(catalog)
    for kind, entries in inputs(catalog).items():
        pairs = list(entries.items())
        for i in range(0, len(pairs), BATCH):
            group = pairs[i : i + BATCH]
            pin = digest([GUIDE, QUESTIONS, EMBEDDING, DIM, kind, group])
            yield kind, group, pin, CACHE / "vectors" / (pin + ".json")


def read_chunk(path, pin, records):
    stored = json.loads(path.read_text(encoding="utf8"))
    if (
        stored["pin"] != pin
        or stored["checksum"] != digest(stored["vectors"])
        or set(stored["vectors"]) != {k for k, _ in records}
        or stored["usage"]["model"] != EMBEDDING
    ):
        raise ValueError("INVALID_SHARD")
    return {k: ensure_vector(v) for k, v in stored["vectors"].items()}, stored["usage"]


def vectors():
    result, bills = {}, []
    for kind, records, pin, path in shards():
        if not path.exists():
            raise ValueError("MISSING_VECTOR_SHARD")
        chunk, usage = read_chunk(path, pin, records)
        result.setdefault(kind, {}).update(chunk)
        bills.append({"kind": kind, "count": len(records), "pin": pin, **usage})
    return result, bills


def build(provider, *, resume_limited=False):
    catalog = load_catalog()
    # Give query vectors priority if the quota interrupts a chunking experiment.
    groups = sorted(shards(), key=lambda item: item[0] == "sentence")
    for kind, records, pin, path in groups:
        require_complete(catalog)
        if path.is_file():
            read_chunk(path, pin, records)
            print(kind, len(records), "CACHED", flush=True)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        # A crash or failed request is never silently resubmitted.
        pending = path.with_suffix(".attempt")
        if pending.exists() and (
            not resume_limited or pending.read_text(encoding="utf8") != "HTTP_429"
        ):
            raise ValueError("PRIOR_UNFINISHED_ATTEMPT")
        # Account for each text in a batch, not just HTTP calls. Avoid bursts.
        while True:
            recent = sorted(
                (file.with_suffix(".attempt").stat().st_mtime, len(items))
                for _, items, _, file in groups
                if file.with_suffix(".attempt").is_file()
            )
            recent = [(ts, n) for ts, n in recent if time.time() - ts < 65]
            if sum(n for _, n in recent) + len(records) <= 96:
                break
            time.sleep(max(0.1, recent[0][0] + 65 - time.time()))
        if pending.exists():
            # Keep the prior rejected attempt. Never retry an ambiguous request.
            rejected = pending.with_suffix(".rejected-429")
            if rejected.exists():
                raise ValueError("LIMIT_PERSISTED")
            pending.rename(rejected)
        require_complete(catalog)
        with pending.open("x", encoding="utf8") as out:
            out.write(pin)
        try:
            rows, usage = provider.embed([value for _, value in records])
            for row in rows:
                ensure_vector(row)
            mapped = {
                key: vector for (key, _), vector in zip(records, rows, strict=True)
            }
            require_complete(catalog)
            save(
                path,
                {
                    "pin": pin,
                    "vectors": mapped,
                    "checksum": digest(mapped),
                    "usage": asdict(usage),
                },
            )
        except ProviderError as exc:
            pending.write_text(str(exc), encoding="utf8")
            raise
        print(
            kind, len(records), "NEW", usage.input_tokens, usage.latency_ms, flush=True
        )


def main():
    args = argparse.ArgumentParser()
    args.add_argument(
        "--create", action="store_true", help="Make paid calls for new shards only"
    )
    args.add_argument(
        "--resume-limited",
        action="store_true",
        help="Continue only missing shards explicitly rejected with HTTP 429",
    )
    opts = args.parse_args()
    if opts.create:
        if all(path.exists() for *_, path in shards()):
            print("All requested batches already exist.")
        else:
            provider = Gemini()
            os.environ.pop("GEMINI_API_KEY", None)
            build(provider, resume_limited=opts.resume_limited)
    arrays, bills = vectors()
    print({name: len(value) for name, value in arrays.items()})
    print(
        "batches",
        len(bills),
        "known_tokens",
        sum(x["input_tokens"] or 0 for x in bills),
    )


if __name__ == "__main__":
    main()
