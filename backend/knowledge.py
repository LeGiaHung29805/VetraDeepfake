"""Interactive manual-v1 administration; secrets are never command-line arguments."""

import argparse
import json
from getpass import getpass
from pathlib import Path
from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError

from .app.access import auth
from .app.knowledge_releases import service
from .app.knowledge_releases.models import ManualManifest
from .app.storage.db import engine, one
from .app.storage.transactions import Actor, Problem


def main():
    parser = argparse.ArgumentParser(description="Manage reviewed manual fixture knowledge")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check")
    check.add_argument("manifest", type=Path)
    install = commands.add_parser("install")
    install.add_argument("manifest", type=Path)
    head = install.add_mutually_exclusive_group(required=True)
    head.add_argument("--initial", action="store_true")
    head.add_argument("--expected-current", type=UUID)
    activate = commands.add_parser("activate")
    activate.add_argument("release", type=UUID)
    activate.add_argument("--expected-current", required=True, type=UUID)
    revoke = commands.add_parser("revoke")
    revoke.add_argument("kind", choices=["CARD", "SOURCE", "RELEASE"])
    revoke.add_argument("target")
    revoke.add_argument(
        "--reason", required=True, choices=["SOURCE_WITHDRAWN", "INCORRECT_CONTENT", "EXPIRED"]
    )
    args = parser.parse_args()
    try:
        body = None
        if args.command in ("check", "install"):
            if args.manifest.stat().st_size > 250000:
                raise ValueError("MANIFEST_SIZE")
            body = ManualManifest.model_validate_json(args.manifest.read_bytes()).model_dump(
                mode="json"
            )
            if args.command == "check":
                print(
                    json.dumps(
                        {
                            "status": "STRUCTURE_VALID",
                            "label": body["label"],
                            "cards": len(body["cards"]),
                            "note": "Database approvals, rights and expiry are rechecked on install.",
                        }
                    )
                )
                return
        credentials = auth.Login(
            handle=input("Publisher handle: "),
            password=getpass("Password: "),
            otp=getpass("Current authenticator code: "),
        )
        # This administrative process has separate migrate credentials. HTTP app
        # and worker roles retain read-only grants on all manual content.
        with engine("migrate").begin() as c:
            token, profile = auth.login(c, "STAFF", credentials, None, False)
            principal = one(
                c,
                "SELECT principal_id,org_id FROM principals WHERE principal_id=:p",
                p=profile["id"],
            )
            actor = Actor(
                principal.principal_id, principal.org_id, "STAFF", tuple(profile["capabilities"])
            )
            if args.command == "install":
                release = service.install(c, actor, body, args.expected_current)
            elif args.command == "activate":
                release = service.activate(c, actor, args.release, args.expected_current)
            else:
                target = UUID(args.target) if args.kind == "RELEASE" else args.target
                service.revoke(c, actor, args.kind, target, args.reason)
                release = None
            auth.revoke(c, token, False)
        print(json.dumps({"status": "COMMITTED", "release_id": str(release) if release else None}))
    except (ValueError, Problem, OSError, SQLAlchemyError):
        raise SystemExit(
            "Command rejected. Check the manifest, current head, source rights and staff approval; no partial update committed."
        ) from None


if __name__ == "__main__":
    main()
