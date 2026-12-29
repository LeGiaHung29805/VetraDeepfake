"""Opt-in localhost replay of the existing OR-A23 cases.

Run from the repository root with python -B -m scripts.vee_or24_loopback.
Requires the same disposable vetra_test PostgreSQL as backend/tests/conftest.py.
The browser, model provider and production database are never used.
"""

import asyncio
import json
import os
import socket
import ssl
import sys
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path
from queue import Queue
from tempfile import TemporaryDirectory
from threading import Thread

import pytest


@contextmanager
def transport(app, cert, key, requests, record):
    """One serial test client. Synchronize only after reading the wire response."""
    import httpx2
    import uvicorn

    completed = Queue()

    async def tracked(scope, receive, send):
        try:
            await app(scope, receive, send)
        except BaseException as exc:
            completed.put(exc)
            raise
        else:
            completed.put(None)

    def settled(response):
        # ASGI may still be doing deferred work after the final response byte.
        # Match TestClient's barrier without polling, sleeping or rewriting the body.
        response.read()
        if response.request.url.path.endswith("/rag-lookup"):
            record["lookup_arrived"] = time.perf_counter()
        error = completed.get(timeout=15)
        if error is not None:
            raise error
        requests.append(response.status_code)
        if response.status_code != 200:
            return
        path = response.request.url.path
        if path.endswith("/rag-lookup"):
            return
        if path.endswith("/context-preview"):
            proposal = response.json()
            record.setdefault("previews", []).append(
                {k: proposal[k] for k in ("version", "decision", "intent", "reason")}
            )
            return
        if "/vee/v2/sessions/" in path:
            view = response.json()
            question = view.get("question") or {}
            record["views"].append(
                {
                    "version": view["version"],
                    "state": view["state"],
                    "rule": view["decision"]["rule"],
                    "action": view["decision"]["action"],
                    "question": question.get("question_id"),
                    "issue": question.get("issue"),
                    "cards": [
                        card["id"]
                        for card in (view.get("knowledge") or {}).get("cards", [])
                    ],
                    "explain": (view.get("explanation") or {}).get("status"),
                    "attachment": view["technical"]["attachment"],
                }
            )
        elif "/traces/" in path:
            trace = response.json()
            record["events"] = [
                {k: e.get(k) for k in ("reason", "status", "duration_ms")}
                for e in trace["events"]
                if e["stage"] == "VEE"
            ]
            record["lookup"] = trace["vee"]["digest"]["lookup"]
            record["reason"] = trace["vee"]["digest"]["knowledge_reason"]

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(
            uvicorn.Config(
                tracked,
                ssl_certfile=cert,
                ssl_keyfile=key,
                access_log=False,
                proxy_headers=False,
                log_level="warning",
                lifespan="off",
                timeout_graceful_shutdown=10,
            )
        )

        def serve():
            with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
                runner.run(server.serve(sockets=[sock]))

        thread = Thread(target=serve, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 10
            while not server.started:
                if not thread.is_alive() or time.monotonic() >= deadline:
                    raise RuntimeError("Local HTTPS server did not start")
                time.sleep(0.02)
            with httpx2.Client(
                base_url=f"https://127.0.0.1:{sock.getsockname()[1]}",
                headers={"Host": "testserver"},
                trust_env=False,
                verify=ssl.create_default_context(cafile=cert),
                event_hooks={"response": [settled]},
                timeout=15,
            ) as client:
                yield client
        finally:
            server.should_exit = True
            thread.join(15)
            if thread.is_alive():
                raise RuntimeError("Local HTTPS server did not stop")


@pytest.fixture(autouse=True)
def loopback(request, env, tmp_path, monkeypatch):
    from backend.serve import certificate
    from backend.tests import test_identity_consent
    from backend.tests.test_vee_risk_benchmark import use_local_pools

    use_local_pools(env, monkeypatch, request)
    params = request.node.callspec.params
    if "label" in params:
        label = params["label"]
    else:
        case = params.get("case_id") or request.node.name.split("_")[1].upper()
        assert case in {f"CT{index:02d}" for index in range(1, 13)}
        label = case + "-" + params["arm"]
    record = {"case": label, "views": [], "events": []}
    requests = []
    # Keep create_app lazy, after setup_auto configures this case's flags.
    # The existing owner and operator helpers both use this client factory.
    with TemporaryDirectory(dir=tmp_path) as tmp, ExitStack() as stack:

        def client(app, *, base_url):
            assert base_url == "https://testserver"
            cert, key = certificate(Path(tmp))
            return stack.enter_context(transport(app, cert, key, requests, record))

        monkeypatch.setattr(test_identity_consent, "TestClient", client)
        yield
    if target := os.getenv("VETRA_OR24_EVIDENCE"):
        out = Path(target)
        out.mkdir(exist_ok=True, parents=True)
        with (out / f"{label}.json").open("x", encoding="utf8") as file:
            json.dump(record | {"requests": len(requests)}, file, indent=2)
    print(label, "https_requests", len(requests))
    assert bool(requests) == (label not in {"E2", "E4", "CT10-a", "CT10-b"})


if __name__ == "__main__":
    if sys.argv[1:] == ["--context"]:
        cases = [
            "backend/tests/test_vee_revision.py::test_ct01_screen_lifecycle",
            "backend/tests/test_vee_revision.py::test_ct05_correct_or_withdraw_check",
            "backend/tests/test_vee_revision_guards.py::test_ct07_direct_auth_survives_progress_edit",
            "backend/tests/test_vee_revision.py::test_ct10_selected_new_fee_contract",
            "backend/tests/test_vee_revision.py::test_ct11_removing_parent_vs_progress_keeps_q07",
            "backend/tests/test_vee_revision.py::test_other_context_branches_http",
        ]
    elif not sys.argv[1:]:
        cases = ["backend/tests/test_vee_or24.py::test_scenario"]
    else:
        raise SystemExit("Use --context for CT01-CT12 or no arguments for OR24")
    sys.exit(
        pytest.main(
            [
                "-p",
                "no:cacheprovider",
                "--capture=tee-sys",
                "--tb=short",
                "-v",
                *cases,
            ],
            plugins=[sys.modules[__name__]],
        )
    )
