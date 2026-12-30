"""One bounded G4a request. Keep the same grounding contract in both profiles."""

import http.client
import os
import ssl
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from time import perf_counter

from backend.app.vee.gemini import HOST, ProviderError

from ..generation import aliases, grounded
from ..lite.client import MODEL as LITE
from ..lite.client import VERSION as LITE_VERSION
from ..lite.client import price as lite_price
from ..lite.client import verify_model, wire
from ..pairs import digest, dump, require
from ..provider import (
    EMBED,
    candidate,
    check_model,
    decode,
    generation,
    price,
    usage,
    wire_id,
)
from ..provider import MODEL as FLASH
from ..provider import VERSIONS as FLASH_VERSIONS
from .cases import Case
from .miss import Miss

VERSIONS = {FLASH: FLASH_VERSIONS[FLASH], LITE: LITE_VERSION}
ARMS = {"original": FLASH, "compact": FLASH, "lite": LITE}
LIMIT = 3.0
# Observe late responses separately for network diagnosis. Never feed one
# back into the response path, even when the validation would have succeeded.
OBSERVE_SECONDS = 10


def charge(model, prompt, output):
    return lite_price(prompt, output) if model == LITE else price(model, prompt, output)


def wire_key(model, body):
    return wire(body) if model == LITE else wire_id("G4a", body)


def payload(case, arm, current, denied=()):
    if isinstance(case, Miss):
        require(arm == "lite", "BAD_ARM")
        return case.request(current, denied)
    pack = case.pack(current, denied)
    raw = generation("G4a", pack)
    if arm == "original":
        return raw
    require(arm in ARMS, "BAD_ARM")
    # Keep every condition, citation and licensed alternative. No numeric
    # choice substitution: the provider must return the full sentences.
    cfg = decode(raw)["generationConfig"]
    cfg["maxOutputTokens"] = 192
    cfg["responseJsonSchema"]["properties"]["sentences"]["maxItems"] = len(case.cards)
    sources = pack["sources"]
    require(len({s["condition"] for s in sources}) == 1, "MIXED_CONTEXT")
    lines = [
        "Chép nguyên văn một câu cho mỗi mã nguồn, kèm đúng mã đó trong refs. Không thêm ý.",
        sources[0]["condition"],
        pack["query"],
        *(s["ref"] + " " + dump(s["choices"]).decode() for s in sources),
    ]
    return dump(
        {
            "contents": [{"role": "user", "parts": [{"text": "\n".join(lines)}]}],
            "generationConfig": cfg,
        }
    )


def evaluate(case, response, current, denied=()):
    if isinstance(case, Miss):
        return case.evaluate(response, current, denied)
    case.pack(current, denied)
    value = candidate(response, "G4a")
    return value, grounded(
        value,
        aliases(case.cards),
        [c.topic for c in case.cards],
        denied,
        signals=current,
    )


class Transport:
    """No redirects, no retry, TLS verification, same host for the complete run."""

    def __init__(self, credential):
        require(
            not os.environ.get("CI") and credential and credential.isascii(),
            "NO_ACCESS",
        )
        self._credential = credential
        self._context = ssl.create_default_context()
        self._conn = None

    def close(self):
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def _request(
        self,
        model,
        body=None,
        *,
        fresh=False,
        deadline=None,
        before_send=None,
        sent=None,
    ):
        is_embedding = model == EMBED and body is not None
        require(model in VERSIONS or is_embedding, "BAD_MODEL")
        budget = 5 if is_embedding else OBSERVE_SECONDS
        method = ":embedContent" if is_embedding else ":generateContent"
        if is_embedding and (type(body) is not bytes or not 0 < len(body) <= 8192):
            raise ProviderError("INPUT_LIMIT")
        if fresh:
            self.close()
        if self._conn is None:
            self._conn = http.client.HTTPSConnection(
                HOST, context=self._context, timeout=budget
            )
        c = self._conn
        t0 = perf_counter()
        reuse = c.sock is not None
        try:
            if not reuse:
                c.timeout = budget
                c.connect()
            opened = perf_counter()
            if deadline is not None and opened >= deadline:
                raise ProviderError("CONNECT_DEADLINE")
            c.sock.settimeout(max(0.001, budget - (opened - t0)))
            url = "/v1beta/models/" + model
            if before_send is not None:
                before_send()
            if deadline is not None and perf_counter() >= deadline:
                raise ProviderError("CONNECT_DEADLINE")
            if perf_counter() - t0 >= budget:
                raise ProviderError("TIMEOUT")
            c.request(
                "GET" if body is None else "POST",
                url if body is None else url + method,
                body=body,
                headers={
                    "x-goog-api-key": self._credential,
                    "Content-Type": "application/json",
                },
            )
            if sent is not None:
                sent()
            reply = c.getresponse()
            headers = perf_counter()
            if reply.status != 200:
                raise ProviderError(f"HTTP_{reply.status}")
            if c.sock:
                c.sock.settimeout(max(0.001, budget - (headers - t0)))
            raw = reply.read(65537)
            end = perf_counter()
            if len(raw) > 65536:
                raise ProviderError("RESPONSE_LIMIT")
            if is_embedding and end - t0 > budget:
                raise ProviderError("TIMEOUT")
            return raw, {
                "reuse": reuse,
                "connect_ms": ms(opened - t0),
                "headers_ms": ms(headers - t0),
                "network_ms": ms(end - t0),
            }
        except TimeoutError:
            self.close()
            raise ProviderError("TIMEOUT") from None
        except (OSError, http.client.HTTPException, ProviderError) as exc:
            self.close()
            if isinstance(exc, ProviderError):
                raise
            raise ProviderError("TRANSPORT_ERROR") from None
        finally:
            if fresh or body is None:
                self.close()

    def metadata(self, model):
        raw, _ = self._request(model)
        card = decode(raw, 65536)
        if model == LITE:
            verify_model(card)
        else:
            check_model(model, card)
        return digest(card)

    def embed(self, body, *, deadline=None, before_send=None, sent=None):
        """Only for the serial, pinned owner batch, on the same origin as Lite."""
        if not body or os.getenv("VETRA_CONTEXT_LAB") != "1" or os.getenv("CI"):
            raise ProviderError("LAB_DISABLED")
        return self._request(
            EMBED, body, deadline=deadline, before_send=before_send, sent=sent
        )

    def generate(self, model, body, fresh, deadline, *, before_send=None, sent=None):
        require(model in VERSIONS, "BAD_MODEL")
        return self._request(
            model,
            body,
            fresh=fresh,
            deadline=deadline,
            before_send=before_send,
            sent=sent,
        )


def ms(seconds):
    return round(seconds * 1000, 4)


@dataclass(frozen=True)
class Call:
    case: Case | Miss
    arm: str
    wire: str
    hold: int

    @property
    def model(self):
        return ARMS[self.arm]

    @property
    def key(self):
        return digest(["LT2", self.case.identity, self.arm])

    @classmethod
    def prepare(cls, case, arm):
        model = ARMS[arm]
        raw = payload(case, arm, case.signals)
        hold = charge(
            model, len(raw) + 256, decode(raw)["generationConfig"]["maxOutputTokens"]
        )
        return cls(case, arm, wire_key(model, raw), hold)

    def commit(self):
        return [
            self.case.group,
            self.case.turn,
            self.arm,
            self.wire,
            self.key,
            self.hold,
        ]


def measure(
    call,
    client,
    pool: ThreadPoolExecutor,
    live,
    deliver,
    *,
    started=None,
    clock=perf_counter,
):
    """live() is called before sending, on receipt and again at the decision boundary."""
    t0 = clock() if started is None else started
    data = {
        "group": call.case.group,
        "turn": call.case.turn,
        "arm": call.arm,
        "model": call.model,
        "required": call.case.required,
        "wire": call.wire,
        "eligible": False,
        "valid": False,
        "deadline_hit": False,
    }
    paid = None
    sent = False

    def fallback():
        nonlocal sent
        if not sent:
            sent = True
            data["fallback_ms"] = ms(clock() - t0)
            deliver(None)

    try:
        raw = payload(call.case, call.arm, *live())
        require(wire_key(call.model, raw) == call.wire, "WIRE_CHANGED")
        require(clock() - t0 < LIMIT, "DEADLINE")
        data["eligible"] = True
        future = pool.submit(
            client.generate, call.model, raw, call.arm == "original", t0 + LIMIT
        )
        try:
            raw_response, metrics = future.result(timeout=max(0, t0 + LIMIT - clock()))
        except TimeoutError:
            data["deadline_hit"] = True
            fallback()
            # The decision is final. The serial experiment drains this *same*
            # response only to account for tokens and measure its lateness.
            raw_response, metrics = future.result()
        received = clock()
        data.update(metrics)
        response = decode(raw_response, 65536)
        require(
            response.get("modelVersion")
            in {
                None,
                call.model,
                VERSIONS[call.model],
                "gemini-" + VERSIONS[call.model],
            },
            "MODEL_DRIFT",
        )
        data["response_digest"] = digest(response)
        data["usage"] = u = usage(response, call.model)
        paid = charge(call.model, u["input"], u["output"])
        answer, proof = evaluate(call.case, response, *live())
        call.case.pack(*live())
        data["proof"] = proof["digest"]
        data["valid"] = True
    except ProviderError as exc:
        data["error"] = str(exc)
    except (
        ValueError,
        TypeError,
        IndexError,
        KeyError,
        AttributeError,
        RecursionError,
        OverflowError,
    ) as exc:
        known = {
            "DEADLINE",
            "DENIED",
            "STALE",
            "INVALID_GROUNDING",
            "UNSUPPORTED_CLAIM",
            "MISSING_CONDITION",
            "WIRE_CHANGED",
            "MODEL_DRIFT",
            "SCHEMA",
            "INCOMPLETE",
            "BAD_SIZE",
            "SCHEMA_INVALID",
            "INVALID_USAGE",
            "RIGHTS_DENIED",
            "INVALID_JSON",
            "CANDIDATES",
            "EXTRA_PARTS",
        }
        data["error"] = str(exc) if str(exc) in known else "INVALID_RESPONSE"
    elapsed = clock() - t0
    data["ready_ms"] = ms(elapsed)
    if "network_ms" in data:
        data["post_ms"] = ms(clock() - received)
    if elapsed >= LIMIT or data["deadline_hit"]:
        data["deadline_hit"] = True
        data.setdefault("error", "DEADLINE")
    if not data["valid"] or data["deadline_hit"]:
        data["result"] = "V2"
        fallback()
        state = (
            "UNKNOWN_SENT"
            if data["error"] in {"TIMEOUT", "TRANSPORT_ERROR"}
            else "REJECTED"
        )
        return state, data, paid
    deliver(answer)
    data["result"] = "ACCEPTED"
    return "SUCCEEDED", data, paid
