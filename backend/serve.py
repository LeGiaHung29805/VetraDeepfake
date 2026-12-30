"""Local HTTPS runner. Private key stays in the user's profile, outside source control."""

import os
from datetime import UTC, datetime, timedelta
from ipaddress import ip_address
from pathlib import Path
from types import SimpleNamespace

import uvicorn
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from starlette.responses import HTMLResponse
from starlette.staticfiles import StaticFiles

from .app.analysis.service import seed
from .app.jobs.runner import lifespan_for
from .app.main import create_app
from .app.storage.db import engine, execute


def certificate(folder):
    cert = folder / "localhost.crt"
    key = folder / "localhost.key"
    now = datetime.now(UTC)
    if (
        key.exists()
        and cert.exists()
        and x509.load_pem_x509_certificate(cert.read_bytes()).not_valid_after_utc > now
    ):
        return str(cert), str(key)
    private = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "localhost")])
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(private.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=30))
        .add_extension(
            x509.SubjectAlternativeName(
                [x509.DNSName("localhost"), x509.IPAddress(ip_address("127.0.0.1"))]
            ),
            critical=False,
        )
        .sign(private, hashes.SHA256())
    )
    key.write_bytes(
        private.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    cert.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
    return str(cert), str(key)


def website(db, *, test=False, origin="https://testserver", vee_rag=None):
    app = create_app(
        db.app, test=test, lifespan=lifespan_for(db), test_origin=origin, vee_rag=vee_rag
    )
    dist = Path(__file__).resolve().parents[1] / "frontend/dist"
    if (dist / "index.html").is_file():
        index = (dist / "index.html").read_text(encoding="utf8")

        @app.get("/staff/", include_in_schema=False)
        @app.get("/staff", include_in_schema=False)
        @app.get("/", include_in_schema=False)
        @app.get("/index.html", include_in_schema=False)
        def home():
            return HTMLResponse(
                index.replace("<head>", '<head><meta name="vetra-web" content="1">', 1)
            )

        app.mount("/", StaticFiles(directory=dist, html=True))
    return app


if __name__ == "__main__":
    folder = Path(os.environ["LOCALAPPDATA"]) / "VetraDeepfake/postgres"
    with engine().begin() as c:
        execute(c, "SELECT 1 FROM consent_heads LIMIT 1")
    cert, key = certificate(folder)
    os.environ.setdefault("VETRA_WEB_ORIGIN", "https://127.0.0.1:8443")
    with engine("migrate").begin() as c:
        seed(c)
    db = SimpleNamespace(app=engine(), worker=engine("worker"), purge=engine("purge"))
    uvicorn.run(
        website(db),
        host="127.0.0.1",
        port=8443,
        ssl_keyfile=key,
        ssl_certfile=cert,
        proxy_headers=False,
        access_log=False,
    )
