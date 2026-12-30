"""Gemini 3.5 Flash-Lite for the transferred G1 slots only. No fallback or retries."""

import hashlib
import http.client
import os
import ssl
from datetime import UTC, datetime
from time import monotonic

from backend.app.vee.gemini import HOST, ProviderError

from ..ledger import Stop
from ..pairs import digest, require
from ..provider import OUTPUT, candidate, decode, free_access, usage

MODEL = "gemini-3.5-flash-lite"
VERSION = "3.5-flash-lite-07-2026"
TERMS = {
    "model": MODEL,
    "version": VERSION,
    "through": "2026-12-31",
    "input_tenths": 3,
    "output_tenths": 25,
    "units": "tenths USD per million tokens",
    "step": "G1",
    "timeout": 10,
    "max_output": OUTPUT["G1"],
    "tier": "FREE",
    "authorized_usd": 0,
    "max_calls": 16,
}
BAD_RESPONSE = frozenset(
    {
        "MODEL_DRIFT",
        "SCHEMA",
        "CANDIDATES",
        "INVALID_JSON",
        "EXTRA_PARTS",
        "BAD_SPAN",
        "INCOMPLETE",
        "BAD_TARGET",
        "BAD_POLARITY",
        "BAD_CODE",
        "UNSUPPORTED",
        "INVALID_USAGE",
        "UNEXPECTED_FIELDS",
        "BAD_SIZE",
        "BAD_USAGE",
    }
)


def wire(body):
    return digest([MODEL, hashlib.sha256(body).hexdigest()])


def price(prompt, output):
    """Ceiling in micro-USD at the reference tariff, never an invoice."""
    if prompt is None or output is None:
        return None
    require(all(type(x) is int and x >= 0 for x in (prompt, output)), "INVALID_USAGE")
    return (TERMS["input_tenths"] * prompt + TERMS["output_tenths"] * output + 9) // 10


def hold(call):
    require(call.step == "G1" and 0 < len(call.body) <= 8192, "UNREGISTERED_REQUEST")
    return price(len(call.body) + 256, OUTPUT["G1"])


def access(pin):
    free_access()
    if (
        os.getenv("CI")
        or os.getenv("VETRA_CONTEXT_LAB") != "1"
        or os.getenv("VETRA_CONTEXT_APPROVED_MANIFEST") != pin
        or os.getenv("VETRA_GEMINI_MODEL") != MODEL
    ):
        raise Stop("LAB_DISABLED")
    if datetime.now(UTC).date().isoformat() > TERMS["through"]:
        raise Stop("PRICE_UNKNOWN")


def verify_model(info):
    require(
        info.get("name") == "models/" + MODEL
        and info.get("version") == VERSION
        and "generateContent" in info.get("supportedGenerationMethods", ()),
        "MODEL_DRIFT",
    )
    return {"name": info["name"], "version": VERSION, "sha256": digest(info)}


class Client:
    def __init__(self, pin):
        access(pin)
        self.pin = pin
        self._key = os.environ.pop("GEMINI_API_KEY", "").strip()
        if not self._key or not self._key.endswith(
            os.environ["VETRA_CONTEXT_VERIFIED_SUFFIX"]
        ):
            raise Stop("UNVERIFIED_PROJECT")
        self.tls = ssl.create_default_context()
        self.metadata = verify_model(decode(self._request(None), 65536))

    def _request(self, body):
        access(self.pin)
        timeout = TERMS["timeout"]
        start = monotonic()
        url = "/v1beta/models/" + MODEL
        conn = http.client.HTTPSConnection(HOST, timeout=timeout, context=self.tls)
        try:
            conn.request(
                "GET" if body is None else "POST",
                url if body is None else url + ":generateContent",
                body=body,
                headers={
                    "x-goog-api-key": self._key,
                    "Content-Type": "application/json",
                },
            )
            if conn.sock:
                conn.sock.settimeout(max(0.001, timeout - (monotonic() - start)))
            reply = conn.getresponse()
            if reply.status != 200:
                raise ProviderError(f"HTTP_{reply.status}")
            if conn.sock:
                conn.sock.settimeout(max(0.001, timeout - (monotonic() - start)))
            data = reply.read(65537)
            if len(data) > 65536:
                raise ProviderError("RESPONSE_LIMIT")
            if monotonic() - start > timeout:
                raise ProviderError("TIMEOUT")
            return data
        except TimeoutError:
            raise ProviderError("TIMEOUT") from None
        except (OSError, ValueError, http.client.HTTPException):
            raise ProviderError("TRANSPORT_ERROR") from None
        finally:
            conn.close()

    def collect(self, call):
        data = {
            "kind": "LIVE" if type(self) is Client else "MOCK",
            "model": MODEL,
            "version": VERSION,
            "metadata": self.metadata,
            "request": wire(call.body),
            "original_slot": call.wire,
            "access": "FREE",
            "verified_utc": os.environ["VETRA_CONTEXT_VERIFIED_UTC"],
        }
        state, amount = "REJECTED", None
        start = monotonic()
        try:
            raw = self._request(call.body)
            data["ms"] = round((monotonic() - start) * 1000, 3)
            response = decode(raw, 65536)
            reported = response.get("modelVersion")
            require(
                reported in {None, MODEL, VERSION, "gemini-" + VERSION}, "MODEL_DRIFT"
            )
            data["reported_version"] = reported
            data["response_digest"] = digest(response)
            data["usage"] = u = usage(response, MODEL)
            amount = price(u["input"], u["output"])
            value = candidate(response, "G1")
            data["complete"] = True
            data["value"] = call.validate(value)
            data["validated_ms"] = round((monotonic() - start) * 1000, 3)
            state = "SUCCEEDED"
        except ProviderError as exc:
            code = str(exc)
            data["error"] = code
            state = (
                "UNKNOWN_SENT" if code in {"TIMEOUT", "TRANSPORT_ERROR"} else "FAILED"
            )
        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
            IndexError,
            OverflowError,
            RecursionError,
        ) as exc:
            code = str(exc)
            data["error"] = code if code in BAD_RESPONSE else "INVALID_RESPONSE"
        data.setdefault("ms", round((monotonic() - start) * 1000, 3))
        return state, data, amount
