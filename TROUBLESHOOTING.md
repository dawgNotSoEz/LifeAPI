# Troubleshooting

- Docker pipe missing or HTTP 500 during startup — wait for docker version to show a Server section, then rerun setup. Check Docker Desktop Linux engine status if it persists.
- Port occupied — choose an unused POSTGRES_PORT in .env and rerun setup.
- Authentication failed — check environment overrides and restore the original .env from secure storage. PostgreSQL reads initialization credentials only on first volume creation. Preserve the volume.
- Wrong Python — confirm python -V reports 3.12 before creating a fresh environment.

Android SDK 37 uses package platforms;android-37.0 in this toolchain. The custom preview variant needs explicit manifest handling. Keep usesCleartextTraffic false. If pairing fails, confirm the phone trusts the server certificate, the URL ends in /api/v1 and the device is reachable. Never disable certificate checks to work around connection problems.
