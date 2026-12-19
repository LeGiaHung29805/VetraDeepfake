"""API-only loopback development server using an existing localhost certificate."""

import argparse
import asyncio
import os
import ssl
from datetime import UTC, datetime
from ipaddress import ip_address
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit

import uvicorn
from cryptography import x509
from dotenv import dotenv_values

from .app.jobs.runner import lifespan_for
from .app.main import create_app
from .app.storage.db import engine, execute


def loopback_origin(value):
    """Accept a canonical HTTPS origin, never a network-wide development binding."""
    try:
        url = urlsplit(value)
        if (
            url.scheme != "https"
            or url.hostname not in {"localhost", "127.0.0.1"}
            or url.username is not None
            or url.password is not None
            or url.path not in {"", "/"}
            or url.query
            or url.fragment
            or not 0 < (443 if url.port is None else url.port) < 65536
        ):
            raise ValueError
    except ValueError:
        raise argparse.ArgumentTypeError("Expected an HTTPS loopback origin") from None
    port = "" if url.port in {None, 443} else f":{url.port}"
    return f"https://{url.hostname}{port}"


def existing_certificate(cert, key, origins):
    """Validate existing files; never create certificates or change a trust store."""
    cert, key = Path(cert).resolve(), Path(key).resolve()
    certificate = x509.load_pem_x509_certificate(cert.read_bytes())
    now = datetime.now(UTC)
    if not certificate.not_valid_before_utc <= now < certificate.not_valid_after_utc:
        raise ValueError("The existing development certificate is not currently valid")
    san = certificate.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    for origin in origins:
        host = urlsplit(origin).hostname
        if host == "localhost":
            valid = host in san.get_values_for_type(x509.DNSName)
        else:
            valid = ip_address(host) in san.get_values_for_type(x509.IPAddress)
        if not valid:
            raise ValueError("The existing certificate does not cover the configured loopback host")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(cert, key)
    return str(cert), str(key)


def development_settings(root=None):
    root = root or Path(__file__).resolve().parents[1]
    settings = {}
    # Match Vite's local-backend mode and keep all values server-side.
    for name in (".env", ".env.local", ".env.local-backend", ".env.local-backend.local"):
        settings.update(
            {
                k: v
                for k, v in dotenv_values(root / name).items()
                if k.startswith("VETRA_DEV_") and v is not None
            }
        )
    settings.update(os.environ)
    return settings


def options(argv=None):
    settings = development_settings()
    folder = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "VetraDeepfake/postgres"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--api-origin",
        type=loopback_origin,
        default=settings.get("VETRA_DEV_API_ORIGIN", "https://localhost:8445"),
    )
    parser.add_argument(
        "--frontend-origin",
        type=loopback_origin,
        default=settings.get("VETRA_DEV_WEB_ORIGIN", "https://localhost:5173"),
    )
    parser.add_argument(
        "--cert", default=settings.get("VETRA_DEV_CERT", str(folder / "localhost.crt"))
    )
    parser.add_argument(
        "--key", default=settings.get("VETRA_DEV_KEY", str(folder / "localhost.key"))
    )
    parser.add_argument(
        "--check", action="store_true", help="Validate TLS configuration without DB/startup"
    )
    result = parser.parse_args(argv)
    if (urlsplit(result.api_origin).port or 443) == (urlsplit(result.frontend_origin).port or 443):
        parser.error("Vite and the API must use separate ports")
    try:
        result.cert, result.key = existing_certificate(
            result.cert, result.key, [result.api_origin, result.frontend_origin]
        )
    except (OSError, ValueError, x509.ExtensionNotFound, ssl.SSLError):
        parser.error(
            "Cannot use the existing localhost certificate/key; check files, SAN and validity"
        )
    return result


def api_application(db, *, test=False, origin="https://localhost:5173"):
    return create_app(db.app, test=test, lifespan=lifespan_for(db), test_origin=origin)


def run_development_server(server, *, sockets=None):
    # Windows Proactor transports report spurious connection-reset callbacks when
    # Chromium closes TLS keep-alive sockets. Use the same selector loop as our
    # split HTTPS integration tests, without suppressing exceptions or TLS checks.
    factory = asyncio.SelectorEventLoop if os.name == "nt" else None
    with asyncio.Runner(loop_factory=factory) as runner:
        runner.run(server.serve(sockets=sockets))


def main(argv=None):
    config = options(argv)
    if config.check:
        print("Existing HTTPS loopback configuration is valid; no trust-store changes")
        return
    # Only this process receives the development origin. Production settings stay separate.
    os.environ["VETRA_WEB_ORIGIN"] = config.frontend_origin
    db = SimpleNamespace(app=engine(), worker=engine("worker"), purge=engine("purge"))
    with db.app.begin() as connection:
        execute(connection, "SELECT 1 FROM consent_heads LIMIT 1")
    run_development_server(
        uvicorn.Server(
            uvicorn.Config(
                api_application(db),
                host="127.0.0.1",
                port=urlsplit(config.api_origin).port or 443,
                ssl_certfile=config.cert,
                ssl_keyfile=config.key,
                ssl_version=ssl.PROTOCOL_TLS_SERVER,
                access_log=False,
                proxy_headers=False,
            )
        )
    )


if __name__ == "__main__":
    main()
