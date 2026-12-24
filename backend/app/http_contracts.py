"""Compose a versioned contract without modifying the frozen ENG03 document."""

import json
from copy import deepcopy
from pathlib import Path

from .http_models import Revisions

ROOT = Path(__file__).resolve().parents[2]
U = "/api/v1/deepfake"
A = "/api/v1/admin"
WRITES = {"post", "put", "delete", "patch"}


def cookie_only(operation):
    schemes = {key for choice in operation.get("security", []) for key in choice}
    return bool(schemes) and "bearerAuth" not in schemes


def include_web(api, router):
    mounts = getattr(api.state, "web_mounts", [])
    mounts.append(router)
    api.state.web_mounts = mounts
    api.include_router(router, prefix="/web", include_in_schema=False)


def header(name, *, required=True, **schema):
    return {
        "name": name,
        "in": "header",
        "required": required,
        "schema": {"type": "string", **schema},
    }


def parameters(operation, additions):
    existing = {(p["in"], p["name"].lower()) for p in operation.get("parameters", [])}
    operation.setdefault("parameters", []).extend(
        p for p in additions if (p["in"], p["name"].lower()) not in existing
    )


def publish(api):
    baseline = json.loads((ROOT / "contracts/ENG03_OpenAPI_v4.4.json").read_text(encoding="utf8"))
    schema = api.openapi()
    for name, values in baseline["components"].items():
        schema["components"].setdefault(name, {}).update(deepcopy(values))
    components = schema["components"]
    components["schemas"]["StaffLogin"] = deepcopy(components["schemas"]["Login"])
    components["schemas"]["StaffLogin"]["required"] = ["handle", "password", "otp"]
    components["schemas"]["StaffLogin"]["properties"]["otp"] = {
        "type": "string",
        "pattern": "^[0-9]{6}$",
        "writeOnly": True,
    }
    components["securitySchemes"].update(
        {
            "userSession": {"type": "apiKey", "in": "cookie", "name": "__Host-vetra-user"},
            "staffSession": {"type": "apiKey", "in": "cookie", "name": "__Host-vetra-staff"},
        }
    )
    context = json.loads(
        (ROOT / "specs/backend/009-backend-foundation/contracts/context.schema.json").read_text(
            encoding="utf8"
        )
    )
    components["schemas"]["OwnerContext"] = json.loads(
        json.dumps(context).replace("#/$defs/", "#/components/schemas/OwnerContext/$defs/")
    )
    revisions = Revisions.model_json_schema(ref_template="#/components/schemas/{model}")
    components["schemas"].update(revisions.pop("$defs", {}))
    components["schemas"]["Revisions"] = revisions
    error = {
        "description": "Request rejected",
        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}},
    }
    for path, operations in schema["paths"].items():
        for method, operation in operations.items():
            if method not in {"get", *WRITES}:
                continue
            if path in baseline["paths"]:
                extensions = [
                    p for p in operation.get("parameters", []) if p["in"] in {"query", "header"}
                ]
                source = deepcopy(baseline["paths"][path][method])
                source["security"] = baseline["security"]
                parameters(source, extensions)
                operations[method] = operation = source
                if path == A + "/models/promote":
                    operation["x-availability"] = "BLOCKED_OPERATIONS_APPROVAL"
            else:
                operation.setdefault("responses", {}).update(
                    {
                        str(code): deepcopy(error)
                        for code in (400, 401, 403, 404, 409, 422, 429, 503)
                    }
                )
            if path.endswith(("/context", "/stop", "/reopen", "/revisions")):
                name = (
                    "OwnerContext"
                    if path.endswith("/context")
                    else "Revisions"
                    if path.endswith("/revisions")
                    else "Session"
                )
                operation["responses"]["200"]["content"]["application/json"]["schema"] = {
                    "$ref": "#/components/schemas/" + name
                }
            if method in WRITES:
                parameters(operation, [header("Idempotency-Key", minLength=1, maxLength=200)])
            cookie_auth = "/auth/" in path or "/consents" in path
            if cookie_auth:
                public = path.endswith(("/auth/register", "/auth/login"))
                operation["security"] = (
                    []
                    if public
                    else [{"staffSession" if path.startswith(A) else "userSession": []}]
                )
                if method in WRITES:
                    parameters(operation, [header("Origin")])
                    if not public:
                        parameters(operation, [header("X-CSRF-Token", minLength=1)])
                if path == A + "/auth/login":
                    operation["requestBody"]["content"]["application/json"]["schema"] = {
                        "$ref": "#/components/schemas/StaffLogin"
                    }
            elif cookie_only(operation) and method in WRITES:
                parameters(operation, [header("Origin"), header("X-CSRF-Token", minLength=1)])
            if path == U + "/analyze":
                parameters(
                    operation,
                    [
                        header("Retention-Policy", required=False),
                        header("Retention-Notice", required=False),
                    ],
                )
    from .monitoring.models import OPS_MEDIA, VEE_MEDIA, OpsOverviewV3, OpsTraceV3

    for model in (OpsOverviewV3, OpsTraceV3):
        definition = model.model_json_schema(ref_template="#/components/schemas/{model}")
        for key, component in definition.pop("$defs", {}).items():
            components["schemas"].setdefault(key, component)
        components["schemas"][model.__name__] = definition

    for suffix, name in [("overview", "OpsOverview"), ("traces/{trace_id}", "OpsTrace")]:
        schema["paths"][A + "/monitoring/" + suffix]["get"]["responses"]["406"] = deepcopy(error)
        schema["paths"][A + "/monitoring/" + suffix]["get"]["responses"]["200"]["content"][
            OPS_MEDIA
        ] = {"schema": {"$ref": "#/components/schemas/" + name}}
        schema["paths"][A + "/monitoring/" + suffix]["get"]["responses"]["200"]["content"][
            VEE_MEDIA
        ] = {"schema": {"$ref": "#/components/schemas/" + name + "V3"}}
    # Public machine-readable web contract is separate from the bearer API.
    web = deepcopy(schema)
    web["info"]["title"] = "Vetra same-origin web API"
    web["paths"] = {
        path: deepcopy(operations)
        for path, operations in schema["paths"].items()
        if "/auth/" in path
        or "/consents" in path
        or any(cookie_only(op) for op in operations.values())
    }
    for route in (
        route for router in getattr(api.state, "web_mounts", []) for route in router.routes
    ):
        path = getattr(route, "path", "")
        if path not in schema["paths"]:
            continue
        for method in getattr(route, "methods", set()):
            method = method.lower()
            if method not in schema["paths"][path]:
                continue
            op = deepcopy(schema["paths"][path][method])
            op["operationId"] = "web_" + op["operationId"]
            op["security"] = [{"staffSession" if path.startswith(A) else "userSession": []}]
            if method in WRITES:
                parameters(op, [header("Origin"), header("X-CSRF-Token", minLength=1)])
            if path == U + "/analyze":
                for p in op["parameters"]:
                    if p["name"] in {"Retention-Policy", "Retention-Notice"}:
                        p["required"] = True
            web["paths"].setdefault("/web" + route.path, {})[method] = op
    # Web presentation fields never enter the frozen bearer components.
    for name, additions in {
        "Assessment": {
            "vee_state": {"type": "string"},
            "vee_protocol": {"enum": ["V2", "V2_DISABLED"]},
            "vee_result_state": {"type": "string"},
            "knowledge_update_available": {"type": "boolean"},
        },
        "Receipt": {"vee_state": {"type": "string"}},
        "OwnerContext": {"vee_state": {"type": "string"}},
    }.items():
        web["components"]["schemas"]["Web" + name] = deepcopy(components["schemas"][name])
        web["components"]["schemas"]["Web" + name].setdefault("properties", {}).update(additions)
        web = json.loads(
            json.dumps(web).replace(
                "#/components/schemas/" + name, "#/components/schemas/Web" + name
            )
        )
    api.openapi = lambda: schema
    api.state.web_openapi = web
