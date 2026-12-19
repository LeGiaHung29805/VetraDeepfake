"""Opt-in workflow through separate Vite/API HTTPS servers and a disposable DB schema."""

import asyncio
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

from backend.dev import api_application, options

from .fakes.operator import provision

pytestmark = pytest.mark.skipif(
    os.getenv("VETRA_DEV_BROWSER_TEST") != "1",
    reason="requires existing trusted localhost certificate, Vite and Chromium",
)


def test_split_https_knowledge_workflow(env, tmp_path):
    config = options([])
    frontend = Path(__file__).resolve().parents[2] / "frontend"
    accounts = {}
    for role in ("editor", "reviewer", "publisher"):
        _, login, secret = provision(env, role)
        step = int(time.time() // 30)
        accounts[role] = {
            "login": login,
            "codes": {step + i: pyotp.TOTP(secret).at((step + i) * 30) for i in range(16)},
        }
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
            with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
                runner.run(api.serve(sockets=[api_socket]))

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
                result = subprocess.run(
                    ["node", "tests/frontend.mjs", "--workflow", web_origin],
                    input=json.dumps({"accounts": accounts}).encode(),
                    cwd=frontend,
                    env=process_env,
                    capture_output=True,
                    check=False,
                    timeout=240,
                )
                # Browser credentials are disposable, but do not include stdin in failures.
                assert result.returncode == 0, result.stdout.decode() + result.stderr.decode()
                assert "workflow" in result.stdout.decode().lower()
        finally:
            if vite is not None:
                vite.terminate()
                vite.wait(timeout=15)
            api.should_exit = True
            thread.join(20)
            assert not thread.is_alive()
