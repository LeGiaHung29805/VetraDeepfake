"""Export the application and same-origin contracts; never modify ENG03 v4.4."""

import json
from pathlib import Path

from backend.app.main import create_app
from backend.app.storage.db import engine


def main():
    root = Path(__file__).resolve().parents[1]
    app = create_app(engine(test=True), test=True)
    monitoring = (
        root / "specs/backend/008-system-monitoring/contracts/monitoring.openapi.json"
    )
    spec = json.loads(monitoring.read_text(encoding="utf8"))
    spec["info"]["version"] = "ops-v3"
    for path, methods in spec["paths"].items():
        document = app.state.web_openapi if path.startswith("/web/") else app.openapi()
        source = document["paths"][path]["get"]
        methods["get"]["parameters"] = source["parameters"]
        methods["get"]["responses"]["200"]["content"] = source["responses"]["200"][
            "content"
        ]
    components = app.openapi()["components"]["schemas"]
    for key in (
        "OpsOverviewV3",
        "OpsTraceV3",
        "VeeMetrics",
        "VeeDigest",
        "VeeCoverage",
        "VeeRatio",
        "VeeSummary",
        "VeeCaseTrace",
        "VeeEvent",
        "StepContext",
        "RagObservation",
        "RagTotals",
    ):
        spec["components"]["schemas"][key] = components[key]
    monitoring.write_text(
        json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    folder = root / "specs/backend/009-backend-foundation/contracts"
    for name, document in (
        ("backend.openapi.json", app.openapi()),
        ("web.openapi.json", app.state.web_openapi),
    ):
        (folder / name).write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )
        print(name, len(document["paths"]), "paths")


if __name__ == "__main__":
    main()
