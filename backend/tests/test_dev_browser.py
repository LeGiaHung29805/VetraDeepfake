"""Opt-in workflow through separate Vite/API HTTPS servers and a disposable DB schema."""

import json
import os
import socket
import ssl
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from threading import Thread

import pyotp
import pytest
import uvicorn

from backend.dev import api_application, options, run_development_server

from .fakes.operator import provision

pytestmark = pytest.mark.skipif(
    os.getenv("VETRA_DEV_BROWSER_TEST") != "1",
    reason="requires existing trusted localhost certificate, Vite and Chromium",
)


@pytest.fixture
def split_https(env, tmp_path, caplog):
    config = options([])
    frontend = Path(__file__).resolve().parents[2] / "frontend"
    with socket.socket() as api_socket, socket.socket() as web_socket:
        api_socket.bind(("127.0.0.1", 0))
        web_socket.bind(("127.0.0.1", 0))
        api_origin = f"https://localhost:{api_socket.getsockname()[1]}"
        web_origin = f"https://localhost:{web_socket.getsockname()[1]}"
        web_socket.close()
        api = uvicorn.Server(
            uvicorn.Config(
                api_application(env, test=True, origin=web_origin),
                ssl_certfile=config.cert,
                ssl_keyfile=config.key,
                access_log=False,
                proxy_headers=False,
                log_level="warning",
                timeout_keep_alive=1,
                timeout_graceful_shutdown=8,
            )
        )

        def serve():
            run_development_server(api, sockets=[api_socket])

        thread = Thread(target=serve, daemon=True)
        thread.start()
        vite = None
        try:
            for _ in range(100):
                if api.started:
                    break
                time.sleep(0.05)
            assert api.started
            process_env = {
                **os.environ,
                "VETRA_DEV_WEB_ORIGIN": web_origin,
                "VETRA_DEV_API_ORIGIN": api_origin,
                "VETRA_DEV_CERT": config.cert,
                "VETRA_DEV_KEY": config.key,
                "VETRA_STRICT_TLS": "1",
            }
            with (tmp_path / "vite.log").open("wb") as log:
                vite = subprocess.Popen(
                    ["node", "node_modules/vite/bin/vite.js", "--mode", "local-backend"],
                    cwd=frontend,
                    env=process_env,
                    stdout=log,
                    stderr=log,
                )
                context = ssl.create_default_context()
                for _ in range(100):
                    assert vite.poll() is None, "Vite exited during startup"
                    try:
                        with urllib.request.urlopen(
                            web_origin + "/", context=context, timeout=2
                        ) as response:
                            assert response.status == 200
                            break
                    except (OSError, urllib.error.URLError):
                        time.sleep(0.1)
                else:
                    pytest.fail("Split HTTPS frontend did not become ready")
                yield frontend, web_origin, process_env
        finally:
            if vite is not None:
                vite.terminate()
                vite.wait(timeout=15)
            api.should_exit = True
            thread.join(20)
            assert not thread.is_alive()
            assert not any(
                "_ProactorBasePipeTransport" in record.getMessage() for record in caplog.records
            )


def test_split_https_knowledge_workflow(env, split_https):
    frontend, web_origin, process_env = split_https
    accounts = {}
    for role in ("editor", "reviewer", "publisher"):
        _, login, secret = provision(env, role)
        step = int(time.time() // 30)
        accounts[role] = {
            "login": login,
            "codes": {step + i: pyotp.TOTP(secret).at((step + i) * 30) for i in range(16)},
        }
    result = subprocess.run(
        ["node", "tests/frontend.mjs", "--workflow", web_origin],
        input=json.dumps({"accounts": accounts}).encode(),
        cwd=frontend,
        env=process_env,
        capture_output=True,
        check=False,
        timeout=240,
    )
    assert result.returncode == 0, result.stdout.decode() + result.stderr.decode()
    assert "workflow" in result.stdout.decode().lower()


def test_split_https_retention_receipt_history(env, split_https):
    from datetime import timedelta

    from backend.app.analysis.store import accept
    from backend.app.storage.purge import remove
    from backend.app.storage.transactions import Actor, now

    from .test_identity_consent import client, signup

    frontend, web_origin, process_env = split_https
    web = client(env)
    user = signup(web, "receipt-history")
    with env.app.begin() as c:
        actor = Actor(user["id"], env.a.org, test=True)
        for index in range(21):
            at = now() - timedelta(minutes=index + 1)
            rid = accept(c, actor, f"receipt-{index}", bytes(32), at=at)
            oldest = remove(c, actor, rid, f"erase-{index}", at=at)
    result = subprocess.run(
        ["node", "tests/retention.mjs", web_origin, "--seeded"],
        input=json.dumps(
            {
                "login": {"handle": "receipt-history", "password": "only-a-test-password"},
                "oldest_receipt": str(oldest),
                "seeded_receipts": 21,
            }
        ).encode(),
        cwd=frontend,
        env=process_env,
        capture_output=True,
        check=False,
        timeout=180,
    )
    assert result.returncode == 0, result.stdout.decode() + result.stderr.decode()
    assert '"pagination":true' in result.stdout.decode()
