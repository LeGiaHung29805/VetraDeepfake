"""Real TLS/API pagination against an isolated schema, with fixture-only controls."""

import json
import os
import subprocess
import time
from uuid import uuid4

import pyotp
import pytest

from backend.app.storage.db import execute
from backend.app.storage.purge import remove

from .fakes.operator import provision
from .test_browser import serve_site
from .test_case_pagination import seed

pytestmark = pytest.mark.skipif(
    os.getenv("VETRA_BROWSER_TEST") != "1", reason="requires frontend build + Playwright"
)


def test_case_pagination_website(env, tmp_path):
    original = seed(env, 43)
    op, login, secret = provision(env)

    def configure(site):
        # These controls exist only on this disposable test app, never on create_app.
        @site.post("/_test/advance")
        def advance():
            with env.app.begin() as c:
                remove(c, env.a, original[25].request_id, uuid4().hex)
            with env.migrate.begin() as c:
                execute(
                    c,
                    "UPDATE analysis_requests SET owner_id=:p WHERE request_id=:r",
                    p=env.b.id,
                    r=original[26].request_id,
                )
            seed(env, 1)
            return {"ok": True}

        @site.post("/_test/expire")
        def expire():
            with env.migrate.begin() as c:
                execute(c, "UPDATE investigation_snapshots SET expires_at=created_at")
            return {"ok": True}

        @site.post("/_test/revoke")
        def revoke():
            with env.migrate.begin() as c:
                execute(c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:p", p=op.id)
            return {"ok": True}

        # website mounts the SPA last; test controls must precede its catch-all.
        site.router.routes.sort(
            key=lambda route: not getattr(route, "path", "").startswith("/_test/")
        )

    with serve_site(env, tmp_path, configure=configure) as (frontend, origin):
        step = int(time.time() // 30)
        totp = pyotp.TOTP(secret)
        codes = {step + i: totp.at((step + i) * 30) for i in range(8)}
        subprocess.run(
            ["node", "tests/operator-pagination.mjs", origin],
            check=True,
            input=json.dumps(
                {"login": login, "codes": codes, "original": [str(x.case_ref) for x in original]}
            ).encode(),
            cwd=frontend,
            timeout=180,
        )
