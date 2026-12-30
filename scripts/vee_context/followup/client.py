"""Only the lab process holds the key. One bounded POST per reserved dev slot."""

import http.client
import os
import ssl
from time import monotonic

from backend.app.vee.gemini import HOST, ProviderError

from ..ledger import Stop
from ..lite.client import (
    BAD_RESPONSE,
    MODEL,
    VERSION,
    access,
    price,
    verify_model,
    wire,
)
from ..pairs import digest, require
from ..provider import candidate, decode, usage
from .study import PROFILE


def diagnostic(result, code, frame):
    """An enum only. Never keep rejected text or guesses at the user's facts."""
    if not result:
        return "RESPONSE"
    if code == "UNSUPPORTED":
        if result["decision"] == "SUGGEST":
            if not 0 <= result["target"] < len(frame["targets"]):
                return "TARGET_RANGE"
            if (
                result["support"]["targets"] != [result["target"]]
                or not result["support"]["spans"]
            ):
                return "MISSING_SUPPORT"
            return "SPEAKER_OR_REASON"
        if (
            result["target"] != -1
            or result["selections"]
            or result["support"]["targets"]
        ):
            return "EXTRA_TARGET"
        return "INCONSISTENT_INTENT"
    if code == "BAD_CODE":
        if result["intent"] == "RETRACT":
            return "RETRACTION_WITH_VALUE"
        if not result["selections"]:
            return "NO_CODE"
        t = frame["targets"][result["target"]]
        if result["selections"] == [t["current"]]:
            return "NO_CHANGE"
        return "OUTSIDE_OPTIONS"
    return "VALIDATOR"


class DevClient:
    def __init__(self, pin):
        access(pin)
        self.pin = pin
        self._key = os.environ.pop("GEMINI_API_KEY", "").strip()
        if not self._key or not self._key.endswith(
            os.environ["VETRA_CONTEXT_VERIFIED_SUFFIX"]
        ):
            raise Stop("UNVERIFIED_PROJECT")
        self._context = ssl.create_default_context()
        meta = decode(self._fetch(None, {}), 65536)
        self.metadata = verify_model(meta)

    def _fetch(self, body, phases):
        access(self.pin)
        start = monotonic()
        timeout = PROFILE["timeout"]
        path = "/v1beta/models/" + MODEL
        conn = http.client.HTTPSConnection(HOST, timeout=timeout, context=self._context)

        def boundary(stage):
            elapsed = monotonic() - start
            phases[stage] = round(elapsed * 1000, 3)
            if elapsed >= timeout:
                raise ProviderError("TIMEOUT")
            if conn.sock:
                conn.sock.settimeout(timeout - elapsed)

        try:
            conn.connect()
            boundary("connected")
            conn.request(
                "GET" if body is None else "POST",
                path if body is None else path + ":generateContent",
                body=body,
                headers={
                    "x-goog-api-key": self._key,
                    "Content-Type": "application/json",
                },
            )
            boundary("submitted")
            res = conn.getresponse()
            if res.status != 200:
                raise ProviderError(f"HTTP_{res.status}")
            boundary("headers")
            raw = res.read(65537)
            boundary("received")
            if len(raw) > 65536:
                raise ProviderError("RESPONSE_LIMIT")
            return raw
        except TimeoutError:
            raise ProviderError("TIMEOUT") from None
        except (OSError, ValueError, http.client.HTTPException):
            raise ProviderError("TRANSPORT_ERROR") from None
        finally:
            conn.close()

    def collect(self, slot, call, frame):
        require(
            call.step == "G1"
            and wire(call.body) == slot["wire"]
            and digest(frame) == slot["frame"],
            "INPUT_CHANGE",
        )
        data = {
            "kind": "LIVE" if type(self) is DevClient else "MOCK",
            "access": "FREE",
            "verified_utc": os.environ["VETRA_CONTEXT_VERIFIED_UTC"],
            "model": MODEL,
            "version": VERSION,
            "metadata": self.metadata,
            "variant": slot["variant"],
            "request": slot["wire"],
            "frame": slot["frame"],
            "elapsed_ms": {},
        }
        state, paid, result = "REJECTED", None, None
        start = monotonic()
        try:
            raw = self._fetch(call.body, data["elapsed_ms"])
            data["ms"] = round((monotonic() - start) * 1000, 3)
            if data["ms"] > 1000 * PROFILE["timeout"]:
                raise ProviderError("TIMEOUT")
            decoded = decode(raw, 65536)
            reported = decoded.get("modelVersion")
            require(
                reported in {None, MODEL, VERSION, "gemini-" + VERSION}, "MODEL_DRIFT"
            )
            data["reported_version"] = reported
            data["response_digest"] = digest(decoded)
            data["usage"] = u = usage(decoded, MODEL)
            paid = price(u["input"], u["output"])
            result = candidate(decoded, "G1")
            data["complete"] = True
            data["value"] = call.validate(result)
            state = "SUCCEEDED"
        except ProviderError as exc:
            data["error"] = str(exc)
            state = (
                "UNKNOWN_SENT"
                if str(exc) in {"TIMEOUT", "TRANSPORT_ERROR"}
                else "FAILED"
            )
        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
            IndexError,
            RecursionError,
            OverflowError,
        ) as exc:
            code = str(exc) if str(exc) in BAD_RESPONSE else "INVALID_RESPONSE"
            data["error"] = code
            data["detail"] = diagnostic(result, code, frame)
        data.setdefault("ms", round((monotonic() - start) * 1000, 3))
        data["validated_ms"] = round((monotonic() - start) * 1000, 3)
        return state, data, paid
