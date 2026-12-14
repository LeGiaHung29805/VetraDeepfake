"""Verify the ENG03 delivery and optionally recreate its offline directory layout."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts" / "eng03-v4.4"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assemble", action="store_true")
    args = parser.parse_args()
    entries = json.loads((ROOT / "docs/source-manifest.json").read_text())
    for entry in entries:
        path = ROOT / entry["path"]
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise SystemExit(f"Checksum mismatch: {path}")
        if args.assemble:
            target = OUTPUT / entry["original"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
    print(f"Verified {len(entries)} original files.")
    if args.assemble:
        print(OUTPUT / "ENG03_Workbench_v4.4.html")


if __name__ == "__main__":
    main()
