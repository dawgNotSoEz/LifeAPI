# LifeAPI

A local-first personal activity platform. The foundation runs contract checks and a PostgreSQL development database. No tracking starts during setup.

For local PC monitoring, the activity viewer and Android installation see [Monitoring](MONITORING.md).

## Windows quick start

Install Python 3.12, Git and Docker Desktop with Linux containers. Start Docker Desktop. From PowerShell in the repository root run

```powershell
.\scripts\setup\foundation.ps1
```

This creates a virtual environment and local credentials, installs pinned packages, checks the contracts and authenticates to PostgreSQL. Repeat safely to verify an existing checkout. Use -SkipDatabase for offline contract development after packages are cached. Stop the database with `docker compose stop`.

See [status](PROJECT_STATUS.md), [plan](IMPLEMENTATION_PLAN.md), [requirements](REQUIREMENTS.md) and [troubleshooting](TROUBLESHOOTING.md).

See [Windows collector](apps/windows-agent/README.md) for optional local tracking.


## LifeOS dashboard

Follow [local deployment](DEPLOYMENT.md) to initialize the API, owner account and sync worker first. With Node 24, set LIFEAPI_API_URL in PowerShell to the loopback API origin plus /api/v1. From apps/dashboard run npm ci, npm run build and npm start. Open the printed local address. The dashboard reads real completed sessions and never starts tracking on its own.

## Android preview

See [mobile setup and device tests](apps/mobile/README.md). On Windows the project-local tools can be initialized with scripts/setup/android-sdk.ps1 after reviewing the SDK terms. Run scripts/development/android.ps1 to build and verify an ARM64 test APK. The preview uses an independent test package ID. Connecting to a backend requires trusted HTTPS.
See [Firefox setup](apps/browser-extension/README.md) for optional domain-only enrichment.
