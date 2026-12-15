import json
import os
import re
import socket
import subprocess
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from scripts.deployment.host_dashboard import DASHBOARD, OUTPUT, stage


def test_stage_filters_private_files(tmp_path: Path) -> None:
    source = tmp_path / "app"
    standalone = source / ".next/standalone"
    standalone.mkdir(parents=True)
    (source / ".next/static").mkdir()
    (standalone / "server.js").write_text(json.dumps(str(source)))
    for file in (".env", ".env.local", ".env.production", "password.dpapi"):
        (standalone / file).touch()
    node = tmp_path / "node.exe"
    node.touch()
    out = tmp_path / "stage"
    stage(source, out, node, b"license")
    assert {p.name for p in out.iterdir()} == {
        "server.js",
        "node.exe",
        ".next",
        "LICENSE-node.txt",
    }
    assert (out / "server.js").read_text() == '"."'


@pytest.mark.skipif(
    not (OUTPUT / "node.exe").exists(), reason="Build Windows dashboard first"
)
def test_packaged_dashboard() -> None:
    assert (OUTPUT / "LICENSE-node.txt").read_bytes().startswith(b"Node.js is licensed")
    assert not list(OUTPUT.rglob(".env*"))
    assert json.dumps(str(DASHBOARD))[1:-1] not in (OUTPUT / "server.js").read_text()

    class Probe(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200 if self.path == "/api/v1/devices" else 404)
            self.end_headers()
            self.wfile.write(b'["probe"]')

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    origin = f"http://127.0.0.1:{port}"
    with HTTPServer(("127.0.0.1", 0), Probe) as probe:
        probe.timeout = 10
        server = threading.Thread(target=probe.handle_request, daemon=True)
        server.start()
        env = {key: os.environ[key] for key in ("SYSTEMROOT", "TEMP", "TMP")}
        env.update(
            HOSTNAME="127.0.0.1",
            PORT=str(port),
            LIFEAPI_API_URL=f"http://127.0.0.1:{probe.server_port}/api/v1",
        )
        child = subprocess.Popen(
            [OUTPUT / "node.exe", "server.js"],
            cwd=OUTPUT,
            env=env,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        try:
            for _ in range(80):
                assert child.poll() is None
                try:
                    with urllib.request.urlopen(origin, timeout=3) as response:
                        page = response.read().decode()
                    break
                except urllib.error.URLError:
                    time.sleep(0.1)
            else:
                pytest.fail("Host did not start")
            static = re.search(r'(/_next/static/[^"]+\.js)', page)
            assert static
            with urllib.request.urlopen(origin + static[1], timeout=4) as response:
                assert response.status == 200
            request = urllib.request.Request(
                origin + "/api/devices", headers={"Cookie": "lifeapi=probe"}
            )
            with urllib.request.urlopen(request, timeout=4) as response:
                assert json.load(response) == ["probe"]
        finally:
            child.terminate()
            child.wait(timeout=5)
            server.join(timeout=11)
