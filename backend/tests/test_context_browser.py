"""The opt-in P0 UI uses a real local API, browser and PostgreSQL."""

import os
import subprocess

from .test_browser import pytestmark as browser_mark
from .test_browser import serve_site

pytestmark = browser_mark


def test_vee_context_website(env, tmp_path, monkeypatch):
    from .test_vee_memory import enable

    enable(monkeypatch)
    with serve_site(env, tmp_path) as (frontend, origin):
        subprocess.run(
            [
                "node",
                "--experimental-strip-types",
                "--test",
                "tests/vee-memory.mjs",
                "tests/vee-preview-context.mjs",
                "tests/vee-revision.mjs",
            ],
            check=True,
            cwd=frontend,
            env={**os.environ, "VETRA_CONTEXT_ORIGIN": origin},
            timeout=150,
        )
