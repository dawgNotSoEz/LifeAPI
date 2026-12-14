# Troubleshooting

- Docker pipe missing or HTTP 500 during startup — wait for docker version to show a Server section, then rerun setup. Check Docker Desktop Linux engine status if it persists.
- Port occupied — choose an unused POSTGRES_PORT in .env and rerun setup.
- Authentication failed — check environment overrides and restore the original .env from secure storage. PostgreSQL reads initialization credentials only on first volume creation. Preserve the volume.
- Wrong Python — confirm python -V reports 3.12 before creating a fresh environment.
