"""LifeAPI Host executable entry point."""

import ctypes
import re
import secrets
import sys
import tempfile
from pathlib import Path

import httpx

from apps.host.runtime import Host, HostError
from apps.host.ui import main


def check() -> None:
    main(self_check=True)
    with tempfile.TemporaryDirectory(prefix="LifeAPI test ") as folder:
        host = Host(Path(folder))
        password = secrets.token_urlsafe(24)
        try:
            origin = host.start(password, 0)
            try:
                Host(Path(folder) / "other").start(
                    password, int(origin.rsplit(":", 1)[1])
                )
            except HostError as exc:
                assert "unavailable" in str(exc)
            else:
                raise RuntimeError("Occupied port accepted")
            for attempt in range(2):
                if attempt:
                    host.stop()
                    assert host.start("", 0) == origin
                with httpx.Client(
                    base_url=origin, trust_env=False, timeout=15
                ) as client:
                    page = client.get("/")
                    page.raise_for_status()
                    script = re.search(r'src="(/_next/[^"]+\.js)"', page.text)
                    assert script
                    client.get(script[1]).raise_for_status()
                    assert client.get("/api/devices").status_code == 401
                    assert (
                        client.get(
                            "/", headers={"host": "untrusted.invalid"}
                        ).status_code
                        == 400
                    )
                    body = {"password": password}
                    assert client.post("/api/auth/login", json=body).status_code == 403
                    client.post(
                        "/api/auth/login", json=body, headers={"Origin": origin}
                    ).raise_for_status()
                    client.get("/api/devices").raise_for_status()
                    client.post("/api/v1/auth/login", json=body).raise_for_status()
        finally:
            host.stop()


if __name__ == "__main__":
    if getattr(sys, "frozen", False):
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    if "--self-check" in sys.argv:
        try:
            check()
        except Exception as error:
            if not getattr(sys, "frozen", False):
                raise
            import traceback

            with Path(sys.executable).with_suffix(".check.log").open("w") as output:
                traceback.print_exception(error, file=output)
            sys.exit(1)
    else:
        main()
