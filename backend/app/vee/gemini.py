"""Gemini Developer API. No environment-dependent URL, redirects, body logs or retries."""

import http.client
import json
import math
import os
import ssl
from dataclasses import dataclass
from time import perf_counter

HOST = "generativelanguage.googleapis.com"
EMBEDDING = "gemini-embedding-2"
GENERATION = "gemini-3.5-flash-lite"
DIM = 768
# Standard list rates per million text tokens. See https://ai.google.dev/gemini-api/docs/pricing
RATES = {GENERATION: (0.30, 2.50)}
EMBED_RATE = 0.20


class ProviderError(Exception):
    """Only controlled codes may reach the demo or the experiment report."""


@dataclass(frozen=True)
class Measurement:
    model: str
    latency_ms: float
    input_tokens: int | None
    output_tokens: int | None
    thinking_tokens: int | None
    cost_usd: float | None


def cost(model, prompt, output=0):
    if prompt is None or output is None:
        return None
    if model == EMBEDDING:
        return round(prompt * EMBED_RATE / 1e6, 9)
    if model in RATES:
        rates = RATES[model]
        return round((prompt * rates[0] + output * rates[1]) / 1e6, 9)
    return None


class Gemini:
    def __init__(self, timeout=14):
        self._key = os.getenv("GEMINI_API_KEY", "").strip()
        if not self._key:
            raise ProviderError("NO_CREDENTIAL")
        self.embedding = os.getenv("VETRA_GEMINI_EMBEDDING", EMBEDDING)
        self.generation = os.getenv("VETRA_GEMINI_MODEL", GENERATION)
        if self.embedding != EMBEDDING or self.generation not in {GENERATION, "gemini-3.5-flash"}:
            raise ProviderError("MODEL_NOT_ALLOWED")
        self.timeout = timeout

    def _post(self, model, operation, body):
        start = perf_counter()
        client = http.client.HTTPSConnection(
            HOST, timeout=self.timeout, context=ssl.create_default_context()
        )
        try:
            client.request(
                "POST",
                f"/v1beta/models/{model}:{operation}",
                body=json.dumps(body, ensure_ascii=False).encode(),
                headers={"x-goog-api-key": self._key, "Content-Type": "application/json"},
            )
            response = client.getresponse()
            if response.status != 200:
                raise ProviderError(f"HTTP_{response.status}")
            data = json.loads(response.read(6_000_000))
            if not isinstance(data, dict):
                raise ProviderError("INVALID_RESPONSE")
            return data, round((perf_counter() - start) * 1000, 2)
        except TimeoutError:
            raise ProviderError("TIMEOUT") from None
        except (http.client.HTTPException, OSError, ValueError):
            raise ProviderError("TRANSPORT_ERROR") from None
        finally:
            client.close()

    def embed(self, texts):
        if not 1 <= len(texts) <= 64 or any(not text or len(text) > 1800 for text in texts):
            raise ProviderError("INPUT_LIMIT")
        requests = [
            {
                "model": "models/" + self.embedding,
                "content": {"parts": [{"text": text}]},
                "outputDimensionality": DIM,
            }
            for text in texts
        ]
        data, ms = self._post(self.embedding, "batchEmbedContents", {"requests": requests})
        try:
            vectors = [item["values"] for item in data["embeddings"]]
            if len(vectors) != len(texts) or any(
                len(v) != DIM or not all(math.isfinite(f) for f in v) or not any(v) for v in vectors
            ):
                raise ValueError
            tokens = data.get("usageMetadata", {}).get("promptTokenCount")
            return vectors, Measurement(
                self.embedding, ms, tokens, 0, 0, cost(self.embedding, tokens)
            )
        except (KeyError, ValueError, TypeError, AttributeError):
            raise ProviderError("INVALID_VECTOR") from None

    def count(self, texts):
        # Separate counting endpoint, never presented as invoice data.
        result, _ = self._post(
            self.embedding, "countTokens", {"contents": [{"parts": [{"text": x} for x in texts]}]}
        )
        tokens = result.get("totalTokens")
        if type(tokens) is not int or tokens < 1:
            raise ProviderError("NO_USAGE")
        return tokens

    def generate(self, instruction, inputs, schema):
        prompt = json.dumps(inputs, ensure_ascii=False, separators=(",", ":"))
        if len(prompt) > 4500 or len(instruction) > 2000:
            raise ProviderError("INPUT_LIMIT")
        data, elapsed = self._post(
            self.generation,
            "generateContent",
            {
                "systemInstruction": {"parts": [{"text": instruction}]},
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "responseJsonSchema": schema,
                    "thinkingConfig": {"thinkingLevel": "minimal"},
                    "maxOutputTokens": 384,
                },
            },
        )
        usage = data.get("usageMetadata") or {}
        try:
            prompt_count = usage.get("promptTokenCount")
            output = (
                usage["totalTokenCount"] - prompt_count
                if "totalTokenCount" in usage and prompt_count is not None
                else None
            )
            measurement = Measurement(
                data.get("modelVersion", self.generation),
                elapsed,
                prompt_count,
                output,
                usage.get("thoughtsTokenCount", 0),
                cost(self.generation, prompt_count, output),
            )
            items = data.get("candidates", [])
            if not items or items[0].get("finishReason") != "STOP":
                return None, measurement
            parts = items[0]["content"]["parts"]
            return "".join(p["text"] for p in parts if not p.get("thought")), measurement
        except (KeyError, IndexError, TypeError, ValueError, AttributeError):
            raise ProviderError("INVALID_RESPONSE") from None
