"""Build the portable Next.js host using the installed Windows Node runtime."""

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DASHBOARD = ROOT / "apps/dashboard"
OUTPUT = ROOT / ".tools/host-dashboard"


def ignored(directory: str, names: list[str]) -> set[str]:
    return {
        name
        for name in names
        if name.lower().startswith(".env")
        or name.lower().endswith((".key", ".pem", ".dpapi", ".sqlite3", ".pfx"))
    }


def stage(source: Path, output: Path, node: Path, license_text: bytes) -> None:
    build = source / ".next"
    standalone = build / "standalone"
    if not (standalone / "server.js").is_file():
        raise RuntimeError("Missing standalone server. Run the host dashboard build.")
    shutil.copytree(standalone, output, ignore=ignored)
    shutil.copytree(build / "static", output / ".next/static", ignore=ignored)
    if (source / "public").is_dir():
        shutil.copytree(source / "public", output / "public", ignore=ignored)
    # Next embeds absolute source identifiers in both manifests and server chunks.
    root = json.dumps(str(source), ensure_ascii=False)[1:-1].encode()
    for path in [output / "server.js", *(output / ".next").rglob("*")]:
        if path.suffix in {".js", ".json"} and path.is_file():
            original = path.read_bytes()
            portable = original.replace(root, b".")
            if original != portable:
                path.write_bytes(portable)
    shutil.copyfile(node, output / "node.exe")
    (output / "LICENSE-node.txt").write_bytes(license_text)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse-build", action="store_true")
    args = parser.parse_args()
    executable = shutil.which("node.exe")
    if not executable:
        raise SystemExit("Install Node.js 24 for Windows first.")
    node = Path(executable)
    version = subprocess.check_output([node, "--version"], text=True).strip()
    if not re.fullmatch(r"v24[.]\d+[.]\d+", version):
        raise SystemExit("Expected Node.js 24.")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    license_path = OUTPUT.parent / f"node-{version}-LICENSE.txt"
    if not license_path.exists():
        with urllib.request.urlopen(
            f"https://raw.githubusercontent.com/nodejs/node/{version}/LICENSE",
            timeout=30,
        ) as response:
            license_text = response.read()
        if not license_text.startswith(b"Node.js is licensed"):
            raise RuntimeError("Unexpected Node.js license response")
        license_path.write_bytes(license_text)
    if not args.reuse_build:
        subprocess.run(
            [
                node,
                "--max-old-space-size=448",
                "node_modules/next/dist/bin/next",
                "build",
                "--webpack",
            ],
            cwd=DASHBOARD,
            env={
                **os.environ,
                "LIFEAPI_STANDALONE": "1",
                "NEXT_TELEMETRY_DISABLED": "1",
            },
            check=True,
        )
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        candidate = Path(tmp) / "dashboard"
        stage(DASHBOARD, candidate, node, license_path.read_bytes())
        if OUTPUT.is_symlink() or OUTPUT.is_junction():
            raise RuntimeError("Refusing to replace linked dashboard folder")
        previous = Path(tmp) / "previous"
        if OUTPUT.exists():
            if not (OUTPUT / "LICENSE-node.txt").exists():
                raise RuntimeError("Unexpected contents in dashboard output")
            OUTPUT.rename(previous)
        try:
            candidate.rename(OUTPUT)
        except OSError:
            if previous.exists():
                previous.rename(OUTPUT)
            raise
    print(f"Packaged {version} in {OUTPUT}")


if __name__ == "__main__":
    main()
