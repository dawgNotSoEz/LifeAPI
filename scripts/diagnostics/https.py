"""Run the real reverse proxy with a disposable loopback certificate and no trust store changes."""

import os
import socket
import ssl
import subprocess
import time
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from ipaddress import ip_address
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

import httpx
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


def verify(path: Path) -> None:
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "LifeAPI test")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(minutes=15))
        .add_extension(
            x509.SubjectAlternativeName([x509.IPAddress(ip_address("127.0.0.1"))]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )
    pem = path / "server.pem"
    secret = path / "server.key"
    pem.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    secret.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        address = f"127.0.0.1:{sock.getsockname()[1]}"

    class Probe(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(204)
            self.end_headers()

    server = HTTPServer(("127.0.0.1", 0), Probe)
    Thread(target=server.serve_forever, daemon=True).start()
    env = dict(
        os.environ,
        APPDATA=str(path),
        LOCALAPPDATA=str(path),
        LIFEAPI_HTTPS_NAME="https://" + address,
        LIFEAPI_PRIVATE_IP="127.0.0.1",
        LIFEAPI_CERT_FILE=pem.as_posix(),
        LIFEAPI_KEY_FILE=secret.as_posix(),
        LIFEAPI_API_UPSTREAM=f"127.0.0.1:{server.server_port}",
        LIFEAPI_DASHBOARD_UPSTREAM="127.0.0.1:1",
    )
    command = [
        str(Path(".tools/caddy.exe").resolve()),
        "run",
        "--config",
        str(Path("infrastructure/caddy/Caddyfile").resolve()),
        "--adapter",
        "caddyfile",
    ]
    with subprocess.Popen(command, env=env, cwd=path, stderr=subprocess.PIPE) as proc:
        try:
            with httpx.Client(
                verify=ssl.create_default_context(cafile=str(pem)), trust_env=False
            ) as client:
                for _ in range(50):
                    if proc.poll() is not None:
                        raise RuntimeError(
                            proc.stderr.read().decode()
                            if proc.stderr
                            else "Caddy failed"
                        )
                    try:
                        response = client.get("https://" + address + "/api/v1/devices")
                    except httpx.ConnectError:
                        time.sleep(0.1)
                        continue
                    if (
                        response.status_code != 204
                        or response.headers.get("x-content-type-options") != "nosniff"
                    ):
                        raise RuntimeError("Unexpected upstream or header")
                    print(
                        "Verified loopback TLS certificate and Caddy headers and upstream routing"
                    )
                    return
                raise RuntimeError("TLS handshake failed")
        finally:
            proc.terminate()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        verify(Path(folder))
