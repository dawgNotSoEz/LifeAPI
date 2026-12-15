"""Exercise dashboard controls against an isolated Windows host."""

import secrets
import subprocess
import tempfile
from pathlib import Path

from apps.host.runtime import Host


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        host = Host(Path(folder))
        password = secrets.token_urlsafe()
        try:
            origin = host.start(password, 0)
            subprocess.run(
                ["node", "tests/host.mjs", origin],
                cwd="apps/dashboard",
                input=password,
                text=True,
                timeout=150,
                check=True,
            )
        finally:
            host.stop()


if __name__ == "__main__":
    main()
