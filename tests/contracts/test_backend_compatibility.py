"""Baseline checks only. New endpoints are mounted separately from ENG03 v4.4."""

import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

from backend.app.main import create_app
from backend.app.storage.db import engine

ROOT = Path(__file__).resolve().parents[2]
SPEC = json.loads(
    (ROOT / "contracts/ENG03_OpenAPI_v4.4.json").read_text(encoding="utf-8")
)


def test_v44_contract_inventory():
    operations = [
        (method, op) for path in SPEC["paths"].values() for method, op in path.items()
    ]
    assert len(operations) == 26 and len(SPEC["paths"]) == 24
    assert Counter(op["x-required-role"] for m, op in operations) == {
        "user": 11,
        "editor": 4,
        "reviewer": 4,
        "publisher": 4,
        "operator": 3,
    }
    for method, op in operations:
        assert op.get("security", SPEC["security"]) == [{"bearerAuth": []}]
        if method in {"post", "delete"}:
            assert any(
                p["name"] == "Idempotency-Key" and p["required"]
                for p in op["parameters"]
            )
        assert {"401", "403", "409", "422", "503"} <= op["responses"].keys()
    for schema in SPEC["components"]["schemas"].values():
        Draft202012Validator.check_schema(schema)


def test_ct01_ct02_ct08():
    legacy = SPEC["components"]["schemas"]
    assert "question_id" not in legacy["Session"]["properties"]
    assert legacy["Session"]["additionalProperties"] is False
    assert "partial" in legacy["Monitoring"]["required"]
    proposed = json.loads(
        next(ROOT.glob("specs/backend/009-*/contracts/context.schema.json")).read_text(
            encoding="utf8"
        )
    )
    Draft202012Validator.check_schema(proposed)
    app = create_app(engine("app", True), test=True)
    public = app.openapi()
    paths = public["paths"]
    legacy_paths = set(paths).intersection(SPEC["paths"])
    assert len(legacy_paths) == 24
    assert sum(len(paths[p]) for p in legacy_paths) == 26
    for p in legacy_paths:
        assert paths[p].keys() == SPEC["paths"][p].keys()
        for method, op in paths[p].items():
            if "/monitoring/" in p:
                before = SPEC["paths"][p][method]["responses"]
                assert set(op["responses"]) == set(before) | {"406"}
                for code, response in before.items():
                    if code == "200":
                        assert (
                            op["responses"][code]["content"]["application/json"]
                            == response["content"]["application/json"]
                        )
                        assert (
                            "application/vnd.vetra.ops-v2+json"
                            in op["responses"][code]["content"]
                        )
                    else:
                        assert op["responses"][code] == response
            else:
                assert op["responses"] == SPEC["paths"][p][method]["responses"]
            assert op.get("requestBody") == SPEC["paths"][p][method].get("requestBody")
            assert op["security"] == [{"bearerAuth": []}]
    extras = set(paths) - legacy_paths
    investigation = {
        "/api/v1/admin/" + path
        for path in ("users", "cases", "cases/{id}", "cases/{id}/summary")
    }
    for path in investigation:
        assert set(paths[path]) == {"get"}
        assert paths[path]["get"]["security"] == [{"staffSession": []}]
    extras -= investigation
    reviews = {
        "/api/v1/deepfake/assessments/{id}/reviews": {"get", "post"},
        "/api/v1/deepfake/assessments/{id}/reviews/{rid}": {"delete"},
        "/api/v1/admin/reviews": {"get"},
        "/api/v1/admin/reviews/{rid}/claim": {"post"},
        "/api/v1/admin/reviews/{rid}/resolve": {"post"},
        "/api/v1/admin/reviews/{rid}/conversation": {"get"},
    }
    assert set(reviews) <= extras
    for path, methods in reviews.items():
        assert set(paths[path]) == methods
        realm = "staff" if "/admin/" in path else "user"
        for method in methods:
            assert paths[path][method]["security"] == [{realm + "ReviewSession": []}]
    extras -= set(reviews)
    manual = {
        "/api/v1/admin/knowledge/manual/releases",
        "/api/v1/deepfake/assessments/{request_id}/knowledge",
    }
    assert manual <= extras
    for path in manual:
        assert set(paths[path]) == {"get"}
        assert paths[path]["get"]["security"] == [{"bearerAuth": []}]
    extras -= manual
    workflow = {
        "/api/v1/admin/knowledge/workspace": {"get"},
        "/api/v1/admin/knowledge/build": {"post"},
        "/api/v1/admin/knowledge/sources/{source_id}": {"put"},
        "/api/v1/admin/knowledge/proposals/{card_id}": {"put"},
    }
    assert set(workflow) <= extras
    for path, methods in workflow.items():
        assert set(paths[path]) == methods
        for method in methods:
            assert paths[path][method]["security"] == [{"bearerAuth": []}]
    extras -= set(workflow)
    receipt_path = "/api/v1/deepfake/deletions/{event_id}"
    assert set(paths[receipt_path]) == {"get"}
    assert paths[receipt_path]["get"]["security"] == [{"bearerAuth": []}]
    extras.remove(receipt_path)
    foundation = {
        "/api/v1/deepfake/retention",
        "/api/v1/deepfake/assessments/{request_id}/retention",
        "/api/v1/deepfake/deletions",
    }
    assert foundation <= extras
    for path in foundation:
        assert set(paths[path]) == {"get"}
        assert paths[path]["get"]["security"] == [{"bearerAuth": []}]
    extras -= foundation
    inference = {
        "/api/v1/deepfake/inference/readiness",
        "/api/v1/admin/inference/readiness",
    }
    assert inference <= extras
    for path in inference:
        assert set(paths[path]) == {"get"}
        assert paths[path]["get"]["security"] == [{"bearerAuth": []}]
        assert paths[path]["get"]["responses"]["200"]["content"]["application/json"][
            "schema"
        ] == {"$ref": "#/components/schemas/InferenceReadiness"}
    extras -= inference
    signal_path = "/api/v1/deepfake/assessments/{request_id}/signals"
    assert signal_path in extras and set(paths[signal_path]) == {"get"}
    assert paths[signal_path]["get"]["security"] == [{"bearerAuth": []}]
    assert paths[signal_path]["get"]["responses"]["200"]["content"]["application/json"][
        "schema"
    ] == {"$ref": "#/components/schemas/SignalSummary"}
    extras.remove(signal_path)
    lookup = "/api/v1/deepfake/vee/v2/sessions/{request_id}/rag-lookup"
    vee_paths = {
        lookup: {"post"},
        "/api/v1/deepfake/vee/v2/sessions/{request_id}": {"get", "post"},
        "/api/v1/deepfake/vee/v2/sessions/{request_id}/commands": {"post"},
        "/api/v1/deepfake/vee/v2/sessions/{request_id}/context-preview": {"post"},
        "/api/v1/deepfake/vee/v2/sessions/{request_id}/explanation/withdraw": {"post"},
    }
    assert set(vee_paths) <= extras
    for path, methods in vee_paths.items():
        assert set(paths[path]) == methods
        for method in methods:
            assert paths[path][method]["security"] == [{"bearerAuth": []}]
    # RG02 is an owner-only command. Both surfaces accept only a sealed
    # choice, never a raw prompt. Keep CT08's residual inventory exact.
    for spec, route, auth, extra_headers in (
        (public, lookup, "bearerAuth", set()),
        (
            app.state.web_openapi,
            "/web" + lookup,
            "userSession",
            {"Origin", "X-CSRF-Token"},
        ),
    ):
        assert set(spec["paths"][route]) == {"post"}
        op = spec["paths"][route]["post"]
        assert op["security"] == [{auth: []}]
        assert {
            p["name"] for p in op["parameters"] if p["in"] == "header" and p["required"]
        } == ({"Idempotency-Key"} | extra_headers)
        assert op["requestBody"]["required"]
        assert {"401", "403", "409", "422", "503"} <= op["responses"].keys()
        for body, name, fields in (
            (
                op["requestBody"],
                "VeeRagInput",
                {"expected_version", "bundle_digest", "binding", "release", "code"},
            ),
            (
                op["responses"]["200"],
                "VeeRagAnswer",
                {
                    "version",
                    "binding",
                    "release",
                    "code",
                    "status",
                    "reason",
                    "sources",
                },
            ),
        ):
            assert body["content"]["application/json"]["schema"] == {
                "$ref": "#/components/schemas/" + name
            }
            schema = spec["components"]["schemas"][name]
            assert schema["additionalProperties"] is False
            assert set(schema["required"]) == set(schema["properties"]) == fields
    extras -= set(vee_paths)
    kb = "/api/v1/admin/knowledge/vee"
    kb_paths = {
        **{
            f"{kb}/{path}": "post" for path in ("stage", "review", "activate", "revoke")
        },
        kb + "/releases/{release_id}": "get",
    }
    assert set(kb_paths) <= extras
    for path, method in kb_paths.items():
        assert set(paths[path]) == {method}
        assert paths[path][method]["security"] == [{"bearerAuth": []}]
    extras -= set(kb_paths)
    assert len(extras) == 14
    assert {
        p.rsplit("/", 1)[1]
        for p in extras
        if "/auth/" not in p and "/consents" not in p
    } == {"context", "stop", "reopen", "revisions", "evidence"}
