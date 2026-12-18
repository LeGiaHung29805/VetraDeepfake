"""Private workstation cluster. Never connect to or initialize the system service."""

import argparse
import os
import secrets
import socket
import subprocess
from pathlib import Path

import psycopg
from cryptography.fernet import Fernet
from dotenv import dotenv_values
from psycopg import sql

ROOT = Path(os.environ["LOCALAPPDATA"]) / "VetraDeepfake" / "postgres"
BIN = Path(os.getenv("VETRA_PG_BIN", r"C:\Program Files\PostgreSQL\15\bin"))
DATA = ROOT / "data"
PORT = 55439
CONFIG = ROOT / "local.env"
ROLES = ("migrate", "app", "worker", "purge")


def pg(cmd, *args, check=True):
    return subprocess.run(
        [str(BIN / (cmd + ".exe")), *args],
        cwd=ROOT,
        check=check,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )


def init():
    ROOT.mkdir(parents=True, exist_ok=True)
    if not CONFIG.exists():
        if DATA.exists():
            raise RuntimeError("Existing data directory without local configuration")
        sid = (
            subprocess.check_output(["whoami", "/user", "/fo", "csv", "/nh"], text=True)
            .strip()
            .split('"')[-2]
        )
        subprocess.run(
            ["icacls", str(ROOT), "/inheritance:r", "/grant:r", f"*{sid}:(OI)(CI)F"], check=True
        )
        with CONFIG.open("x", encoding="utf-8") as f:
            for db in ("vetra", "vetra_test"):
                for role in ROLES:
                    user = db + "_" + role
                    password = secrets.token_urlsafe(32)
                    f.write(
                        f"{user.upper()}_URL=postgresql+psycopg://{user}:{password}@127.0.0.1:{PORT}/{db}\n"
                    )
            for key in ("VETRA_KEY", "VETRA_TEST_KEY"):
                f.write(f"{key}={Fernet.generate_key().decode()}\n")
    secret = ROOT / "admin.pw"
    if not DATA.exists():
        if not secret.exists():
            secret.write_text(secrets.token_urlsafe(36), encoding="ascii")
        pg(
            "initdb",
            "-D",
            str(DATA),
            "-U",
            "vetra_local_admin",
            "--auth=scram-sha-256",
            "--encoding=UTF8",
            "--locale=C",
            "--pwfile=" + str(secret),
        )
        with (DATA / "postgresql.conf").open("a", encoding="utf-8") as f:
            f.write(
                f"\nlisten_addresses='127.0.0.1'\nport={PORT}\nlog_min_error_statement=panic\nlog_parameter_max_length_on_error=0\n"
            )
    if pg("pg_ctl", "-D", str(DATA), "status", check=False).returncode:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", PORT))
        pg("pg_ctl", "-D", str(DATA), "-l", str(ROOT / "postgres.log"), "-w", "start")
    values = dotenv_values(CONFIG)
    from sqlalchemy.engine import make_url

    with psycopg.connect(
        host="127.0.0.1",
        port=PORT,
        dbname="postgres",
        user="vetra_local_admin",
        password=secret.read_text(encoding="ascii"),
        autocommit=True,
    ) as c:
        if Path(c.execute("SHOW data_directory").fetchone()[0]).resolve() != DATA.resolve():
            raise RuntimeError("Unexpected cluster")
        for db in ("vetra", "vetra_test"):
            for role in ROLES:
                user = db + "_" + role
                if not c.execute("select 1 from pg_roles where rolname=%s", (user,)).fetchone():
                    pwd = make_url(values[user.upper() + "_URL"]).password
                    c.execute(
                        sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                            sql.Identifier(user), sql.Literal(pwd)
                        )
                    )
            if not c.execute("select 1 from pg_database where datname=%s", (db,)).fetchone():
                c.execute(
                    sql.SQL("CREATE DATABASE {} OWNER {}").format(
                        sql.Identifier(db), sql.Identifier(db + "_migrate")
                    )
                )
            c.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(sql.Identifier(db)))
            for role in ROLES:
                c.execute(
                    sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                        sql.Identifier(db), sql.Identifier(db + "_" + role)
                    )
                )
    print(f"Vetra PostgreSQL ready on localhost:{PORT}. Run Alembic to upgrade.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["start", "stop", "status"])
    action = p.parse_args().action
    if action == "start":
        init()
    else:
        pg("pg_ctl", "-D", str(DATA), action)
