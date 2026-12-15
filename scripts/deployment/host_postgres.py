"""Stage a checksum-pinned Windows PostgreSQL distribution."""

import hashlib
import io
import tarfile
import urllib.request
import zipfile
from pathlib import Path

URL = "https://repo.maven.apache.org/maven2/io/zonky/test/postgres/embedded-postgres-binaries-windows-amd64/16.16.0/embedded-postgres-binaries-windows-amd64-16.16.0.jar"
SHA = "f9244f7a47415f8b777b6113b59209033de598965340926d992a70dcf3f557ad"


def main() -> None:
    tools = Path(__file__).resolve().parents[2] / ".tools"
    tools.mkdir(exist_ok=True)
    package = tools / "pg16.jar"
    if not package.exists():
        urllib.request.urlretrieve(URL, package)
    if hashlib.sha256(package.read_bytes()).hexdigest() != SHA:
        raise ValueError("Invalid .tools/pg16.jar checksum")
    with zipfile.ZipFile(package) as jar:
        payload = jar.read("postgres-windows-x86_64.txz")
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:xz") as tar:
        tar.extractall(tools / "postgres-16.16", filter="data")


if __name__ == "__main__":
    main()
