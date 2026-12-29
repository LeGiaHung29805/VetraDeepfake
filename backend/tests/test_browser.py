"""Optional Chromium integration against a disposable PostgreSQL schema and TLS origin."""

import asyncio
import json
import os
import socket
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from threading import Thread

import pyotp
import pytest
import uvicorn

from backend.serve import certificate, website

from .fakes.operator import provision
from .test_verification_history import Case

pytestmark = pytest.mark.skipif(
    os.getenv("VETRA_BROWSER_TEST") != "1", reason="requires frontend build + Playwright"
)


@contextmanager
def serve_site(env, tmp_path, *, configure=None, vee_rag=None):
    frontend = Path(__file__).parents[2] / "frontend"
    assert (frontend / "dist/index.html").exists()
    cert, key = certificate(tmp_path)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        origin = f"https://127.0.0.1:{sock.getsockname()[1]}"
        site = website(env, test=True, origin=origin, vee_rag=vee_rag)
        if configure:
            configure(site)
        config = uvicorn.Config(
            site,
            ssl_certfile=cert,
            ssl_keyfile=key,
            access_log=False,
            log_level="warning",
            timeout_keep_alive=1,
            timeout_graceful_shutdown=8,
        )
        server = uvicorn.Server(config)

        def serve():
            # Keep the test TLS loop local to the server thread. Windows' default
            # proactor can retain idle Chromium connections after a reset.
            with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
                runner.run(server.serve(sockets=[sock]))

        thread = Thread(target=serve, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            yield frontend, origin
        finally:
            server.should_exit = True
            thread.join(20)
            assert not thread.is_alive()


def test_website(env, tmp_path):
    with serve_site(env, tmp_path) as (frontend, origin):
        subprocess.run(
            ["node", "tests/frontend.mjs", "--https", origin], check=True, cwd=frontend, timeout=180
        )


@pytest.mark.parametrize("authorized", [False, True], ids=["simulated", "authorized"])
def test_vee_v2_website(env, tmp_path, monkeypatch, authorized):
    from threading import Event

    from backend.app.vee.sample_knowledge import revoke

    from .conftest import person
    from .test_case_investigation import staff
    from .test_vee_published_knowledge import activate, command, manifest, stage_review

    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    marker = tmp_path / "revoke-k35"
    stop = Event()
    if authorized:
        monkeypatch.setenv("VETRA_VEE_PUBLISHED_KB", "1")
        crew = tuple(staff(env, role)[0] for role in ("editor", "reviewer", "publisher"))
        release = stage_review(crew, manifest())
        assert activate(crew[2], release, 0)["version"] == 1
    else:
        with env.migrate.begin() as c:
            publisher = person(c, "publisher")

    def withdraw():
        while not stop.wait(0.05):
            if marker.exists():
                if authorized:
                    command(
                        crew[2],
                        "revoke",
                        {"kind": "SOURCE", "target": "D02", "reason": "SOURCE_WITHDRAWN"},
                    )
                else:
                    with env.app.begin() as c:
                        revoke(c, publisher, "CARD", "K35", "SOURCE_WITHDRAWN")
                return

    watcher = Thread(target=withdraw, daemon=True)
    watcher.start()
    try:
        with serve_site(env, tmp_path) as (frontend, origin):
            subprocess.run(
                [
                    "node",
                    "tests/vee-v2.mjs",
                    origin,
                    str(marker),
                    "authorized" if authorized else "simulated",
                ],
                check=True,
                cwd=frontend,
                timeout=170,
            )
    finally:
        stop.set()
        watcher.join(10)
        assert not watcher.is_alive()


def test_operator_website(env, tmp_path):
    x = Case(env)
    x.quick(0)
    x.cmd(1, "finalize", share_codes=False, include_explanation=True)
    Case(env, "08.mp4", handle="bobby")
    _, login, secret = provision(env)
    with serve_site(env, tmp_path) as (frontend, origin):
        # The browser may start on the boundary between two TOTP windows.
        step = int(time.time() // 30)
        totp = pyotp.TOTP(secret)
        codes = {step + i: totp.at((step + i) * 30) for i in range(2)}
        subprocess.run(
            ["node", "tests/frontend.mjs", "--operator", origin],
            check=True,
            input=json.dumps([login, codes]).encode(),
            cwd=frontend,
            timeout=110,
        )


def test_human_review_website(env, tmp_path):
    from .test_human_review import finalized, grant

    x = finalized(env)
    grant(x)
    _, login, secret = provision(env, "case_reviewer")
    with serve_site(env, tmp_path) as (frontend, origin):
        step = int(time.time() // 30)
        totp = pyotp.TOTP(secret)
        codes = {step + i: totp.at((step + i) * 30) for i in range(6)}
        subprocess.run(
            ["node", "tests/frontend.mjs", "--review", origin],
            check=True,
            input=json.dumps({"rid": x.r, "login": login, "codes": codes}).encode(),
            cwd=frontend,
            timeout=170,
        )


def test_monitoring_website(env, tmp_path):
    from uuid import uuid4

    from backend.app.monitoring import telemetry
    from backend.app.storage.db import execute, one
    from backend.app.storage.transactions import now

    from .test_human_review import finalized

    cases = [finalized(env, handle=h) for h in ("alice", "bobby", "carol")]
    x = cases[0]
    x.cmd(2, "reopen", revision=2)
    x.cmd(3, "finalize", share_codes=False, include_explanation=True)
    marker = "PRIVATE-008-CANARY"
    with env.migrate.begin() as c:
        execute(c, "UPDATE principals SET display_name=:m WHERE realm='USER'", m=marker)
        execute(c, "UPDATE analysis_requests SET client_case_ref=:m", m=marker)
        row = one(
            c, "SELECT org_id,trace_id,expires_at FROM analysis_requests WHERE request_id=:r", r=x.r
        )
    with env.app.begin() as c:
        for index in range(2):
            kw = {
                "org": row.org_id,
                "request_id": x.r,
                "trace_id": row.trace_id,
                "synthetic": True,
                "kind": "TIMEOUT",
                "event_id": uuid4(),
                "observed_at": now(),
                "expires_at": row.expires_at,
            }
            telemetry.record(c, **kw)
            if index == 0:
                telemetry.record(c, **kw)
    _, login, secret = provision(env)
    with serve_site(env, tmp_path) as (frontend, origin):
        step = int(time.time() // 30)
        totp = pyotp.TOTP(secret)
        codes = {step + i: totp.at((step + i) * 30) for i in range(6)}
        subprocess.run(
            ["node", "tests/frontend.mjs", "--monitoring", origin],
            check=True,
            input=json.dumps(
                {"login": login, "codes": codes, "model": str(env.bundle), "marker": marker}
            ).encode(),
            cwd=frontend,
            timeout=170,
        )


def test_manual_knowledge_website(env, tmp_path):
    from threading import Event

    from sqlalchemy.exc import SQLAlchemyError

    from backend.app.knowledge_releases import service
    from backend.app.storage.transactions import Problem

    from .test_release_integrity import install

    release, _, people = install(env)
    x = Case(env, "14-voice.mp4")
    x.quick(0)
    x.quick(1)
    x.cmd(2, "finalize", share_codes=False, include_explanation=True)
    install(env, "R2", expected=release, people=people)
    _, login, secret = provision(env)
    signal = tmp_path / "revoke.request"
    stop = Event()
    errors = []

    def revoke():
        try:
            while not stop.wait(0.05):
                if signal.exists():
                    with env.migrate.begin() as c:
                        service.revoke(c, people[2], "CARD", "K05", "SOURCE_WITHDRAWN")
                    return
        except (SQLAlchemyError, Problem, OSError) as e:
            errors.append(e)

    thread = Thread(target=revoke, daemon=True)
    thread.start()
    try:
        with serve_site(env, tmp_path) as (frontend, origin):
            step = int(time.time() // 30)
            totp = pyotp.TOTP(secret)
            codes = {step + i: totp.at((step + i) * 30) for i in range(8)}
            subprocess.run(
                ["node", "tests/frontend.mjs", "--knowledge", origin],
                check=True,
                input=json.dumps(
                    {"rid": x.r, "login": login, "codes": codes, "signal": str(signal)}
                ).encode(),
                cwd=frontend,
                timeout=170,
            )
    finally:
        stop.set()
        thread.join(10)
    assert not thread.is_alive()
    assert not errors


def test_knowledge_workflow_website(env, tmp_path):
    accounts = {}
    for role in ("editor", "reviewer", "publisher"):
        _, login, secret = provision(env, role)
        step = int(time.time() // 30)
        totp = pyotp.TOTP(secret)
        accounts[role] = {
            "login": login,
            "codes": {step + i: totp.at((step + i) * 30) for i in range(12)},
        }
    with serve_site(env, tmp_path) as (frontend, origin):
        subprocess.run(
            ["node", "tests/frontend.mjs", "--workflow", origin],
            check=True,
            input=json.dumps({"accounts": accounts}).encode(),
            cwd=frontend,
            timeout=240,
        )


def test_vee_monitoring_website(env, tmp_path, monkeypatch):
    from .test_vee_monitoring import flags, m01

    flags(monkeypatch)
    m01(env)
    _, login, secret = provision(env)
    with serve_site(env, tmp_path) as (frontend, origin):
        step = int(time.time() // 30)
        totp = pyotp.TOTP(secret)
        codes = {step + i: totp.at((step + i) * 30) for i in range(6)}
        subprocess.run(
            ["node", "tests/frontend.mjs", "--monitoring", origin],
            check=True,
            input=json.dumps(
                {"login": login, "codes": codes, "m01": True, "marker": "PRIVATE-008-CANARY"}
            ).encode(),
            cwd=frontend,
            timeout=170,
        )
