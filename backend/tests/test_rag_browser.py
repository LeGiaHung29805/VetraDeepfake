"""Chromium coverage of Vee, source lookup and the operator trace on one case."""

import json
import os
import subprocess
import time

import pyotp

from . import test_browser
from .fakes.operator import provision

pytestmark = test_browser.pytestmark


def test_rag_lookup_website(env, tmp_path, monkeypatch, request):
    from .test_vee_rag_lookup import setup
    from .test_vee_risk_benchmark import use_local_pools

    use_local_pools(env, monkeypatch, request)

    _, _, rid, _, _, provider = setup(env, monkeypatch)
    _, login, secret = provision(env)
    with test_browser.serve_site(env, tmp_path, vee_rag=provider) as (frontend, origin):
        step = int(time.time() // 30)
        totp = pyotp.TOTP(secret)
        codes = {step + i: totp.at((step + i) * 30) for i in range(7)}
        output = None
        if not os.getenv("CI"):
            dest = frontend.parent / "artifacts" / "vee-bridge001" / "browser-check"
            dest.mkdir(exist_ok=True, parents=True)
            output = str(dest)
        subprocess.run(
            ["node", "tests/vee-rag.mjs", origin],
            check=True,
            input=json.dumps(
                {"login": login, "codes": codes, "rid": rid, "output": output}
            ).encode(),
            cwd=frontend,
            timeout=180,
        )
        assert provider.count == 1
