# Troubleshooting

If Windows sync reports “Wrong device credential”, check that the selected
data directory belongs to this installation. Keep activity.sqlite3 and its
pending queue intact. Use the original API URL and rotate the registered
device with the owner login. If writing the new credential failed, resolve
the disk space or access problem first and rotate again. The previous
local file may remain even after the server invalidated its token.

- Docker pipe missing or HTTP 500 during startup — wait for docker version to show a Server section, then rerun setup. Check Docker Desktop Linux engine status if it persists.
- Port occupied — choose an unused POSTGRES_PORT in .env and rerun setup.
- Authentication failed — check environment overrides and restore the original .env from secure storage. PostgreSQL reads initialization credentials only on first volume creation. Preserve the volume.
- Wrong Python — confirm python -V reports 3.12 before creating a fresh environment.

Android SDK 37 uses package platforms;android-37.0 in this toolchain. The custom preview variant needs explicit manifest handling. Keep usesCleartextTraffic false. If pairing fails, confirm the phone trusts the server certificate, the URL ends in /api/v1 and the device is reachable. Never disable certificate checks to work around connection problems.
