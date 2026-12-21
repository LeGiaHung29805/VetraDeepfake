"""Generated opaque bytes and handoff records; never a trained/approved real model."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from uuid import uuid4


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()


def fixture(tmp_path, *, aggregation="aggregate-1", strategy="M3"):
    root = tmp_path / "bundles"
    root.mkdir()
    report = tmp_path / "approval-report.md"
    report.write_text("TEST_ONLY handoff; no model evaluation", encoding="utf-8")
    catalog = tmp_path / "approvals.json"
    settings = {
        "environment": "inference-test",
        "synthetic": True,
        "device": "cpu",
        "dtype": "float32",
        "bundle_root": str(root),
        "workspace_root": str(tmp_path / "private"),
        "approval_file": str(catalog),
        "report_file": str(report),
        "workers": 1,
        "threads": 1,
        "job_timeout_s": 120,
        "lease_s": 30,
        "heartbeat_s": 5,
        "max_attempts": 3,
        "ram_bytes": 67108864,
        "vram_bytes": 0,
        "temp_bytes": 33554432,
        "max_bundle_bytes": 1048576,
    }
    approvals = []
    manifests = []
    for tag in ("a", "b"):
        folder = root / tag
        folder.mkdir()

        def file(name, data, folder=folder):
            payload = data if isinstance(data, bytes) else canonical(data)
            (folder / name).write_bytes(payload)
            return {
                "path": name,
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size": len(payload),
            }

        branches = []
        for kind, target in (("M1", "VISUAL"), ("M2", "AUDIO")):
            branches.append(
                {
                    "kind": kind,
                    "target": target,
                    "model_version": tag + kind,
                    "final": True,
                    "weights": file(kind + ".bin", ("TEST_ONLY_" + tag + kind).encode()),
                    "class_order": ["REAL", "FAKE"],
                    "fake_logit_sign": 1,
                    "transform_version": "transform-1",
                    "transform_sha256": "1" * 64,
                    "aggregation_version": aggregation,
                }
            )
        fusion = {
            "strategy": strategy,
            "target": "OR",
            "temperature": 1.2,
            "calibration_version": "cal-1",
            "quality_version": "quality-1",
            "parameters": {"visual": 1.0, "audio": 1.0, "bias": 0.0}
            if strategy == "M3"
            else {"gate_bias": 0.0, "gate_visual": 1.0, "gate_audio": -1.0, "bias": 0.0},
            "threshold": None,
        }
        pipeline = "test-pipeline-" + tag
        selection = file(
            "selection.json", {"schema_version": 1, "pipeline_id": pipeline, "branches": branches}
        )
        fusion_ref = file(
            "fusion_report.json", {"schema_version": 1, "pipeline_id": pipeline, "fusion": fusion}
        )
        paired = file(
            "paired_test.json",
            {
                "schema_version": 1,
                "pipeline_id": pipeline,
                "selection_sha256": selection["sha256"],
                "fusion_sha256": fusion_ref["sha256"],
                "comparison_cases": 1,
                "mismatches": 0,
            },
        )
        doc = {
            "schema_version": "inference-bundle/v1",
            "identity": {
                "bundle_id": str(uuid4()),
                "environment": "inference-test",
                "pipeline_id": pipeline,
                "synthetic": True,
                "rights_ref": "test-rights",
                "approval_ref": "test-approval",
            },
            "branches": branches,
            "fusion": fusion,
            "handoff": {"selection": selection, "fusion_report": fusion_ref, "paired_test": paired},
        }
        manifest = folder / "bundle.json"
        manifest.write_bytes(canonical(doc))
        manifests.append(manifest)
        approvals.append(
            {
                "bundle_id": doc["identity"]["bundle_id"],
                "manifest_sha256": hashlib.sha256(canonical(doc)).hexdigest(),
                "environment": "inference-test",
                "pipeline_id": pipeline,
                "synthetic": True,
                "rights_ref": "test-rights",
                "approval_ref": "test-approval",
                "scope": "research-evaluation",
                "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
                "valid_until": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
                "revoked": False,
            }
        )
    catalog.write_bytes(canonical({"schema_version": 1, "approvals": approvals}))
    config = tmp_path / "inference.json"
    config.write_bytes(canonical(settings))
    return config, manifests, catalog
