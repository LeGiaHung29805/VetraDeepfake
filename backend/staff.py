"""Provision a staff account from a private, interactive administrative terminal."""

import argparse
from getpass import getpass

import pyotp
from cryptography.fernet import Fernet

from .app.access.auth import HASHER, Registration
from .app.storage.db import engine, execute, setting


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "role", choices=["case_reviewer", "editor", "reviewer", "publisher", "operator"]
    )
    args = parser.parse_args()
    name = input("Handle: ")
    label = input("Display name: ")
    password = getpass("Password: ")
    if password != getpass("Confirm password: "):
        raise SystemExit("Passwords differ")
    try:
        body = Registration(handle=name, display_name=label, password=password)
    except ValueError:
        raise SystemExit("Invalid display name, handle or password length") from None
    seed = getpass("Authenticator secret (base32, at least 32 characters): ").strip().upper()
    valid = False
    if len(seed) >= 32:
        try:
            valid = pyotp.TOTP(seed).verify(getpass("Current authenticator code: "))
        except ValueError:
            pass
    if not valid:
        raise SystemExit("Invalid authenticator")
    with engine("migrate").begin() as c:
        org = execute(c, "SELECT org_id FROM organizations WHERE code='local'").scalar_one()
        uid = execute(
            c,
            """INSERT INTO principals(org_id,realm,handle_norm,display_name,password_hash,mfa_cipher)
        VALUES(:org,'STAFF',:handle,:label,:pw,:mfa) ON CONFLICT DO NOTHING RETURNING principal_id""",
            org=org,
            handle=body.handle,
            label=body.display_name,
            pw=HASHER.hash(password),
            mfa=Fernet(setting("KEY")).encrypt(seed.encode()),
        ).scalar()
        if not uid:
            raise SystemExit("Staff account already exists")
        execute(
            c,
            "INSERT INTO role_grants(org_id,principal_id,role) VALUES(:org,:id,:role)",
            org=org,
            id=uid,
            role=args.role,
        )
    print("Staff account created.")


if __name__ == "__main__":
    main()
