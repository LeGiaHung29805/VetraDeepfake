"""Rebuild the paired metrics locally. Never request an API key or send an AI call."""

import argparse
import json

from .costs import verify
from .public import REPLICATES, SIZES, recount, verify_private


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--receipts",
        action="store_true",
        help="Also check sealed local inputs, vectors, recorded selections and usage",
    )
    parser.add_argument(
        "--full", action="store_true", help="Include each group and time window"
    )
    args = parser.parse_args()
    result = recount()
    if args.receipts:
        result = verify_private(result)
    verify(result, SIZES, REPLICATES)
    if not args.full:
        result = {
            name: {
                "lookup": v["eligible"],
                "stops": v["no_call"],
                "met": v["targets"],
                "refusal_met": v["refusal_targets"],
                "complete_top5": v["dense_all"]["5"],
                "after_shortlist": v["shortlist_complete"],
                "guarded": v["metrics"]["guarded"],
                "v2": v["metrics"]["v2"],
                "prior_filter": {
                    arm: stats
                    for arm, stats in v["metrics"].items()
                    if arm.startswith("filter_")
                },
                "usage": v.get("usage", {}).get("all"),
            }
            for name, v in result.items()
        }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
