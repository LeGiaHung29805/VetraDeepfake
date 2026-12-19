"""One synchronous CPU fixture worker. No training, real inference or load claim."""

import hashlib
import json
import platform
from pathlib import Path
from uuid import uuid4

from backend.app.jobs.runner import run_once
from backend.app.monitoring import overview, telemetry
from backend.app.monitoring.models import OpsFilters
from backend.app.storage.db import one

from .conftest import person
from .test_analysis_lifecycle import upload
from .test_identity_consent import client, signup


def test_one_worker_report_has_measured_samples_and_resource_scope(env):
    web = client(env)
    user = signup(web, "measure-worker")
    root = Path(__file__).parents[2]
    manifest = root / "backend/app/analysis/fixtures.json"
    clips = json.loads(manifest.read_text(encoding="utf-8"))["clips"]
    for item in clips.values():
        result = upload(web, user, item["file"], key=uuid4().hex)
        assert result.status_code == 202, result.text
        assert run_once(env.worker)
    with env.migrate.begin() as c:
        actor = person(c, "operator")
        pinned = one(
            c,
            "SELECT manifest_hash,pipeline_id FROM model_bundles WHERE bundle_id=:b",
            b=env.bundle,
        )
    telemetry.tick(env.app)
    with env.app.begin() as c:
        data = overview.overview(c, actor, OpsFilters(synthetic=True))
    assert data.counts["cases"] == 6 and data.counts["completed"] == 6
    assert data.counts["error_events"] == data.counts["timeout_events"] == 0
    for phase in data.latency.values():
        assert phase.n == 6 and phase.p95_ms >= phase.p50_ms >= 0
    assert data.groups[0].ram_peak_bytes > 0
    assert data.groups[0].vram_reason == "CPU_ONLY"
    # 08 is ABSTAIN/NONE; it has no separate usable-channel observation.
    assert data.coverage["visual"].observed == 5
    assert data.coverage["audio"].observed == 5
    assert data.coverage["audio"].unobserved == 1
    assert data.coverage["audio"].reason == "PARTIAL_OBSERVATIONS"
    assert data.coverage["audio"].usable == 5
    report = {
        "status": "MEASURED_SYNTHETIC",
        "workers": 1,
        "device": "cpu",
        "os": platform.system(),
        "source": "allowlisted-fixture-decode",
        "pipeline_id": pinned.pipeline_id,
        "bundle_manifest_sha256": pinned.manifest_hash.hex(),
        "fixtures_manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "budget": None,
        "budget_reason": "NOT_DECLARED",
        "resource_scope": "API/worker parent process high-water RSS; ffmpeg child RSS and GPU not measured",
        "A20": {"workers_1": "MEASURED_SYNTHETIC", "workers_2": "NOT_RUN", "workers_4": "NOT_RUN"},
        "observation": data.model_dump(mode="json", by_alias=True),
    }
    path = root / "artifacts/008-one-worker.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
