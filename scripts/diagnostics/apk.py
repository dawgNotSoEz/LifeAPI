"""Verify the standalone preview, including its installed permissions."""

import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile


def verify(sdk: Path, artifact: Path, package: str = "com.lifeapi.preview") -> None:
    binary = sdk / "build-tools" / "37.0.0" / "aapt.exe"
    manifest = subprocess.run(
        [str(binary), "dump", "badging", str(artifact)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout
    for key in [
        f"package: name='{package}'",
        "android.permission.PACKAGE_USAGE_STATS",
        "android.permission.INTERNET",
        "launchable-activity:",
        "arm64-v8a",
    ]:
        if key not in manifest:
            raise RuntimeError(f"Missing APK requirement {key}")
    for key in [
        "application-debuggable",
        "android.permission.READ_CONTACTS",
        "android.permission.RECORD_AUDIO",
        "android.permission.CAMERA",
        "android.permission.READ_SMS",
    ]:
        if key in manifest:
            raise RuntimeError(f"Unexpected APK capability {key}")
    with ZipFile(artifact) as archive:
        if archive.getinfo("assets/index.android.bundle").file_size <= 0:
            raise RuntimeError("Missing JavaScript bundle")
        if archive.testzip():
            raise RuntimeError("APK archive damaged")
    print(
        "Verified APK identity, launch activity, native target, permissions and packaged JS."
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
