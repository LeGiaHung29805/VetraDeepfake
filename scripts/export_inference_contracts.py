"""Export data-only US1 schemas; never export model artifacts or local configuration."""

import json
from pathlib import Path

from backend.app.inference.bundle import Catalog, Manifest
from backend.app.inference.config import InferenceConfig


def main():
    folder = (
        Path(__file__).resolve().parents[1]
        / "specs/backend/010-inference-integration/contracts"
    )
    for name, model in (
        ("bundle", Manifest),
        ("approvals", Catalog),
        ("config", InferenceConfig),
    ):
        document = model.model_json_schema()
        document["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        (folder / (name + ".schema.json")).write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(name + ".schema.json")


if __name__ == "__main__":
    main()
