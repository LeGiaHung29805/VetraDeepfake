"""Offline research registry commands; no training, scoring, or public promotion."""

import argparse
import json
from pathlib import Path

from .app.inference import registry
from .app.inference.bundle import validate
from .app.inference.config import InferenceConfig
from .app.storage.db import engine
from .app.storage.transactions import Problem


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "register", "activate"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--expected-version", type=int)
    args = parser.parse_args()
    try:
        config = InferenceConfig.load(args.config, test=args.test)
        config.check_resources()
        bundle = validate(args.manifest, config)
        version = None
        if args.action != "check":
            db = engine("migrate", args.test)
            with db.begin() as c:
                bid = registry.install(c, config, args.manifest)
                if args.action == "activate":
                    version = registry.activate(
                        c, config, bid, expected_version=args.expected_version
                    )
        print(
            json.dumps(
                {
                    "bundle_id": str(bundle.manifest.identity.bundle_id),
                    "manifest_sha256": bundle.manifest_hash.hex(),
                    "environment": config.environment,
                    "synthetic": config.synthetic,
                    "verification": "METADATA_AND_ARTIFACTS_VERIFIED",
                    "pointer_version": version,
                    "runtime_ready": False,
                    "private_media_enabled": False,
                }
            )
        )
    except Problem as error:
        parser.exit(2, "Bundle unavailable: " + error.code + "\n")


if __name__ == "__main__":
    main()
