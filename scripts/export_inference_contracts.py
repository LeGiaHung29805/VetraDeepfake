"""Export inference data schemas; never export artifacts or local configuration."""

import json
from pathlib import Path

from backend.app.inference.bundle import Catalog, Manifest
from backend.app.inference.channels import AdapterBinding, Observation
from backend.app.inference.config import InferenceConfig
from backend.app.inference.execution import Output
from backend.app.inference.result import Context, SignalSummary


def main():
    folder = (
        Path(__file__).resolve().parents[1]
        / "specs/backend/010-inference-integration/contracts"
    )
    for name, model in (
        ("bundle", Manifest),
        ("approvals", Catalog),
        ("config", InferenceConfig),
        ("adapter", AdapterBinding),
        ("observation", Observation),
        ("context", Context),
        ("signals", SignalSummary),
        ("worker-output", Output),
    ):
        document = model.model_json_schema()
        document["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        (folder / (name + ".schema.json")).write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(name + ".schema.json")


if __name__ == "__main__":
    main()
