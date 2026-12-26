"""Reproducible, opt-in Vietnamese example index. Never takes an arbitrary document or file."""

import hashlib
import json
import os
from dataclasses import asdict
from pathlib import Path

from backend.app.vee.gemini import DIM, EMBEDDING, Gemini, ProviderError, cost
from scripts.vee_rag_eval import corpus

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "artifacts" / "vee-gemini"
VERSION = "edu-vi-v1"


def digest(data):
    return hashlib.sha256(
        json.dumps(data, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
        encoding="utf8",
    )
    os.replace(temp, path)


def query_text(query):
    return "task: search result | query: " + query["text"]


def inputs():
    docs, queries = corpus()
    documents = {}
    for identifier, body in docs.items():
        title, content = body.split("\n", 1)
        documents[identifier] = f"title: {title} | text: {content}"
    result = {"docs": documents, "queries": {q["id"]: query_text(q) for q in queries}}
    if (
        digest(result)
        != "0c44b90ce8f29f80f807925415bfeb926a2721be22a2446304b892bdc10f0386"
    ):
        raise ProviderError("UNAPPROVED_CORPUS")
    return result


def index(provider=None, refresh=False):
    result = {}
    for name, entries in inputs().items():
        pin = digest([VERSION, EMBEDDING, DIM, entries])
        path = CACHE / f"{name}-{pin[:12]}.json"
        if name == "docs" and (
            set(entries).intersection(os.getenv("VETRA_RAG_DENY", "").split(","))
            or any((CACHE / "withdrawn" / ident).exists() for ident in entries)
        ):
            raise ProviderError("SOURCE_REVOKED")
        if not refresh and path.is_file():
            obj = json.loads(path.read_text(encoding="utf8"))
            if (
                obj["pin"] != pin
                or obj["checksum"] != digest(obj["vectors"])
                or set(entries) != set(obj["vectors"])
            ):
                raise ProviderError("INDEX_MISMATCH")
        else:
            if provider is None:
                raise ProviderError("INDEX_NOT_BUILT")
            texts = list(entries.values())
            vectors, measurement = provider.embed(texts)
            details = asdict(measurement)
            details["count_source"] = (
                "usageMetadata" if measurement.input_tokens else "unavailable"
            )
            if measurement.input_tokens is None:
                try:
                    tokens = provider.count(texts)
                    details.update(
                        input_tokens=tokens,
                        cost_usd=cost(EMBEDDING, tokens),
                        count_source="countTokens_grouped",
                    )
                except ProviderError as exc:
                    details["count_source"] = str(exc)
            values = dict(zip(entries, vectors, strict=True))
            obj = {
                "pin": pin,
                "vectors": values,
                "measurement": details,
                "checksum": digest(values),
            }
            save(path, obj)
        result[name] = obj
    return result


if __name__ == "__main__":
    try:
        built = index(Gemini())
        for key, row in built.items():
            print(key, len(row["vectors"]), row["measurement"])
    except ProviderError as error:
        raise SystemExit(str(error)) from None
