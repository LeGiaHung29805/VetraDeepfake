"""Local sample KB revocation. Requires database access and a registered publisher."""

from argparse import ArgumentParser
from uuid import UUID

from ..storage.db import engine, one
from ..storage.transactions import Actor
from .sample_knowledge import REASONS, revoke


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--publisher", required=True, type=UUID)
    parser.add_argument("--test", action="store_true", help="Use vetra_test")
    parser.add_argument("kind", choices=("CARD", "SOURCE", "RELEASE"))
    parser.add_argument("target")
    parser.add_argument("reason", choices=sorted(REASONS))
    args = parser.parse_args()
    with engine("app", args.test).begin() as c:
        row = one(c, "SELECT org_id FROM principals WHERE principal_id=:id", id=args.publisher)
        if not row:
            parser.error("Publisher unavailable")
        actor = Actor(args.publisher, row.org_id, "STAFF", ("publisher",), args.test)
        revoke(c, actor, args.kind, args.target, args.reason)
    print("Sample KB revocation recorded.")


if __name__ == "__main__":
    main()
