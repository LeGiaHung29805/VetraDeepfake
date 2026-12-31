"""Run only public offline controls. No API or database credentials required."""

import argparse
import json
import sys
from pathlib import Path


def deny_network(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
        raise PermissionError("LOCAL_SCORER_NO_NETWORK")


def main():
    sys.addaudithook(deny_network)
    from .local import report
    from .loopback import summarize

    parser = argparse.ArgumentParser()
    parser.add_argument("--ct", type=Path)
    parser.add_argument("--or24", type=Path)
    args = parser.parse_args()
    out = report()
    if args.ct:
        out["context_http"] = summarize(args.ct, True)
    if args.or24:
        out["or_http"] = summarize(args.or24, False)
    print(json.dumps(out, sort_keys=True, indent=2, allow_nan=False))
    return 0 if out["controls_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
