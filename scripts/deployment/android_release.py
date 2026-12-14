"""Sign locally using a dedicated keystore and a current-user DPAPI secret."""

import os
import secrets
import subprocess
import sys
from pathlib import Path

import win32crypt

from scripts.diagnostics.apk import verify


def release() -> None:
    root = Path(__file__).resolve().parents[2]
    home = Path(os.environ["LOCALAPPDATA"]) / "LifeAPI" / "signing"
    home.mkdir(parents=True, exist_ok=True)
    key = home / "release.p12"
    secret = home / "password.dpapi"
    alias = "lifeapi-release"
    env = os.environ.copy()
    if not secret.exists():
        if key.exists() or "--initialize" not in sys.argv:
            raise RuntimeError(
                "Signing credentials unavailable. Restore the original signing files."
            )
        password = secrets.token_urlsafe(36)
        with secret.open("xb") as out:
            out.write(
                win32crypt.CryptProtectData(
                    password.encode(), "LifeAPI signing", None, None, None, 1
                )
            )
    _, data = win32crypt.CryptUnprotectData(secret.read_bytes(), None, None, None, 1)
    env["LIFEAPI_STORE_PASSWORD"] = data.decode()
    if not key.exists():
        if "--initialize" not in sys.argv:
            raise RuntimeError("Missing signing key. Restore original key.")
        subprocess.run(
            [
                "keytool",
                "-genkeypair",
                "-storetype",
                "PKCS12",
                "-keystore",
                str(key),
                "-alias",
                alias,
                "-keyalg",
                "RSA",
                "-keysize",
                "3072",
                "-validity",
                "10950",
                "-storepass:env",
                "LIFEAPI_STORE_PASSWORD",
                "-dname",
                "CN=LifeAPI Personal Release",
            ],
            env=env,
            check=True,
        )
    sdk = root / ".tools" / "android"
    env.update(
        ANDROID_HOME=str(sdk),
        ANDROID_USER_HOME=str(root / ".tools" / "android-user"),
        GRADLE_USER_HOME=str(root / ".tools" / "gradle"),
        JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=2",
        LIFEAPI_KEYSTORE=str(key),
        LIFEAPI_KEY_ALIAS=alias,
        LIFEAPI_KEY_PASSWORD=data.decode(),
    )
    folder = root / "apps" / "mobile" / "android"
    subprocess.run(
        [
            str(folder / "gradlew.bat"),
            ":app:testDebugUnitTest",
            ":app:assembleRelease",
            "--no-daemon",
            "--console=plain",
        ],
        cwd=folder,
        env=env,
        check=True,
    )
    artifact = (
        folder / "app" / "build" / "outputs" / "apk" / "release" / "app-release.apk"
    )
    subprocess.run(
        [
            str(sdk / "build-tools" / "37.0.0" / "apksigner.bat"),
            "verify",
            "--print-certs",
            str(artifact),
        ],
        check=True,
    )
    verify(sdk, artifact, "com.lifeapi")


if __name__ == "__main__":
    release()
