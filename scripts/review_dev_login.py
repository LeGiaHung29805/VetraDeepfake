"""Test the split HTTPS profile with explicitly provided local review credentials.

No account provisioning or corpus mutations. Passwords/TOTP secrets pass via stdin only.
"""

import argparse
import json
import os
import ssl
import subprocess
import time
import urllib.request
from pathlib import Path

import pyotp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accounts", type=Path, required=True)
    parser.add_argument("--origin", default="https://localhost:5173")
    parser.add_argument("--api-origin", default="https://localhost:8445")
    args = parser.parse_args()
    from backend.app.storage.db import engine, rows
    from backend.dev import loopback_origin

    origin = loopback_origin(args.origin)
    api_origin = loopback_origin(args.api_origin)
    # System trust and hostname verification, without a certificate exception.
    context = ssl.create_default_context()
    with urllib.request.urlopen(origin + "/", context=context, timeout=15) as response:
        assert response.status == 200
    with urllib.request.urlopen(
        api_origin + "/openapi.json", context=context, timeout=15
    ) as response:
        assert response.status == 200
    root = Path(__file__).resolve().parents[1]
    accounts = json.loads(args.accounts.read_text(encoding="utf8"))["accounts"]
    with engine().begin() as connection:
        used = rows(
            connection,
            "SELECT handle_norm,last_totp FROM principals WHERE realm='STAFF'",
        )
    handles = {a["handle"] for a in accounts}
    last_step = max(
        (p.last_totp or 0 for p in used if p.handle_norm in handles), default=0
    )
    delay = (last_step + 1) * 30 + 1 - time.time()
    if delay > 60:
        raise RuntimeError("Review account clock state needs inspection")
    if delay > 0:
        time.sleep(delay)
    # Avoid starting on a code-window boundary. Never reset anti-replay state.
    if time.time() % 30 > 25:
        time.sleep(31 - time.time() % 30)
    step = int(time.time() // 30)
    payload = {
        a["role"]: {
            "login": {"handle": a["handle"], "password": a["password"]},
            "codes": {
                step + i: pyotp.TOTP(a["totp_secret"]).at((step + i) * 30)
                for i in range(10)
            },
        }
        for a in accounts
    }
    output = root / "artifacts/dev-vite-https"
    output.mkdir(parents=True, exist_ok=True)
    environment = {**os.environ, "VETRA_DEV_SCREENSHOTS": str(output)}
    result = subprocess.run(
        ["node", "tests/dev-login.mjs", origin],
        input=json.dumps({"accounts": payload}).encode(),
        check=True,
        cwd=root / "frontend",
        env=environment,
        timeout=200,
        capture_output=True,
    )
    report = json.loads(result.stdout)
    (output / "login.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
