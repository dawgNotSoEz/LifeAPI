# Local development

For the end-user downloads see [Start here](START-HERE.md).
Run scripts/deployment/package.ps1 from a Windows checkout with Python
3.12 and Tk after foundation setup. It builds the standalone
dist/LifeAPI-Desktop.exe, the older tray-only dist/LifeAPI.exe and
dist/LifeAPI-Firefox.xpi. Distribute the Desktop executable for local
history and graphical pairing. Its --self-check flag initializes the
viewer and pairing dialog without starting collection. Server setup is
separate. Avoid running the CLI watch process and GUI sync concurrently.

Run the README setup from a trusted checkout. Compose publishes PostgreSQL on loopback port 5432 by default. Change POSTGRES_PORT in .env for conflicts. The lifeapi_database volume survives docker compose stop. Run docker compose up -d --wait to resume.

This setup targets a single private owner. The Compose initialization role remains privileged. Keep the installation private and do not expose the database port.

## M2 · loopback development

From the repository root run setup again after dependencies change. Use a fresh development database. In PowerShell with the project virtual environment active run

    python -m backend.database.connect
    python -m backend.authentication.owner
    python -m uvicorn backend.api.main:create_app --factory --no-access-log

Create the single owner once with a unique password of at least 14 characters. Start the Windows collector once to create its SQLite database. In a second activated terminal set $base to the printed loopback origin with /api/v1 appended, then run

    python -m apps.windows-agent.sync $base --action pair
    python -m apps.windows-agent.sync $base --action watch

Use rotate in place of pair for an existing device. The watch process retries network failures and stops for authorization errors. Stop it with Ctrl+C. Keep the backend and dashboard bound to loopback.

Optional reporting uses LIFEAPI_OLLAMA_URL and LIFEAPI_OLLAMA_MODEL from the backend environment. Leave the URL unset for deterministic reports. Use a numeric loopback origin and a locally installed model supporting JSON schema. The backend never pulls a model automatically.


## M10 · Local packages

Build from the repository root after running the foundation setup. The commands below use the project Python environment.

1. Run scripts/deployment/package.ps1 to create dist/LifeAPI.exe and dist/LifeAPI-Firefox.xpi. Run scripts/deployment/install.ps1 to install the Windows executable under the current user without starting it. Launch it with --paused for first-time setup. Use the existing sync command above in a separate terminal. To remove it, exit the tray and run scripts/deployment/uninstall.ps1. It verifies the installed file against the installation marker and keeps personal data. Neither script configures startup.
2. The Windows binary is unsigned. The XPI is a temporary test package. In Firefox open about:debugging, choose This Firefox, then Load Temporary Add-on. See apps/browser-extension/README.md. Do not disable Firefox signature checks.
3. For Android run scripts/development/android.ps1 first. On this Windows account use python -m scripts.deployment.android_release to reuse the approved personal signing key. Only for a new application identity, --initialize generates a key. Protect %LOCALAPPDATA%\LifeAPI\signing and preserve access to the Windows profile that can unprotect the DPAPI password. Never regenerate a lost key as an update strategy. The signed output is apps/mobile/android/app/build/outputs/apk/release/app-release.apk. This release was copied to dist/LifeAPI-Android.apk. Refresh that copy after rebuilding. Physical installation remains deferred. Follow the mobile README for device tests.

## Private HTTPS

Set LIFEAPI_API_URL in the dashboard process or apps/dashboard/.env.local
to the trusted API base ending in /api/v1. Restart the dashboard after
changes. Keep Next.js on loopback. The proxy must preserve Host and
overwrite X-Forwarded-Proto with the browser-facing scheme. If the API is
unreachable during sign-out, the dashboard clears its local cookie and
warns that the server session may still be valid until expiry.

Use the Caddyfile under infrastructure/caddy with an existing trusted certificate and key. Set LIFEAPI_HTTPS_NAME to the HTTPS site origin, LIFEAPI_PRIVATE_IP to the matching private interface IP, LIFEAPI_CERT_FILE and LIFEAPI_KEY_FILE to protected certificate paths and LIFEAPI_API_UPSTREAM and LIFEAPI_DASHBOARD_UPSTREAM to their loopback host and port. Run caddy validate --config infrastructure/caddy/Caddyfile followed by caddy run --config infrastructure/caddy/Caddyfile. Verify device trust and private reachability before pairing. Leave public ingress closed. The proxy routes /api/v1/* to FastAPI and all other paths to Next.js. Only loopback certificate and routing checks have run here. No private network or system trust settings were changed.

## Optional daily Windows backups

Use the project virtual environment with the Windows collector dependencies
installed. Save a separate recovery passphrase offline. From the repository
root, preview the task, initialize the current user's DPAPI credential once,
run a backup with PostgreSQL available and then register the task.

    ./scripts/deployment/schedule-backup.ps1 -Preview
    python -m scripts.maintenance.daily --initialize
    python -m scripts.maintenance.daily
    ./scripts/deployment/schedule-backup.ps1

The limited task runs at 03:00 local time with the user signed in. It
requests missed runs and three half-hour retries. Docker and the database
must already be running. Check Get-ScheduledTaskInfo -TaskName 'LifeAPI Daily Backup'
for the last result. Remove the schedule with Unregister-ScheduledTask
-TaskName 'LifeAPI Daily Backup'. Removing the task preserves archives and credentials.

Keep %LOCALAPPDATA%\LifeAPI\backups private. Each database has a dedicated
subfolder with one authenticated archive per UTC date. Copy archives to
separate storage for disk failure recovery. Existing same-day files are
verified and reused. By default expired files are counted only. To enable
deletion, explicitly register with -Prune -Days 30 or run the daily module
with --prune --days 30. Only authenticated daily-YYYY-MM-DD.lifeapi files
in that database folder aged at least the configured number of UTC days
are removed after today's archive verifies. Keep manual archives elsewhere.

## Encrypted backups and isolated restore

Run these commands with Docker and the project PostgreSQL service up. Use a new filename in a private directory on a filesystem supporting hard links. The CLI prompts for a separate passphrase of at least 16 characters. Preserve it offline. Each archive contains the configured PostgreSQL database including owner password hashes and historical data. Browser login sessions and device credentials are excluded from new dumps. Windows, Android and Firefox queues, installation settings and signing credentials require separate protection.

    python -m scripts.maintenance.backup backup personal.lifeapi
    python -m scripts.maintenance.backup verify personal.lifeapi
    python -m scripts.maintenance.backup restore personal.lifeapi

New backups are reopened and authenticated before publication. Use verify
after copying an archive. Enter the passphrase at the interactive prompt.
Verification reads the entire encrypted file without Docker or a database
connection and exits with a nonzero status on failure. It checks integrity
and rejects empty dumps. Only a test restore can confirm PostgreSQL usability.

Restore validates the encrypted archive and creates a separate database. It never replaces the original. Only restore archives from trusted sources. Keep collectors paused while verifying the result. To switch over, stop the backend, set LIFEAPI_DATABASE in the backend .env to the printed lifeapi_restore_ name including its 16 hexadecimal digits, run python -m backend.database.connect and restart the API. Check owner login, records, previously requested deletions and revocations before re-enabling collection. Rotate credentials for existing devices. Subsequent backups use the same selection. To roll back, stop the API and restore the original database setting. No database removal is needed.

## Retention and deletion

Use POST /api/v1/privacy/retention with an owner bearer token and an empty JSON object for a dry run. Review raw_days, scroll_days and session_days defaults of 90, 90 and 730. Only apply approved changes by explicitly setting the apply query parameter to true. POST /api/v1/privacy/delete with an aware before timestamp previews removal of completed records through that instant. The confirm field must be true to execute. Expired raw records retain minimal replay markers so a retry cannot recreate the deleted payload. Derived sessions age separately under retention. Manual deletion also removes related feedback and browser intervals. Analytics and reports are computed on demand. Archived backups, exports and device-local copies are independent.

Run python -m scripts.maintenance.retention to preview Windows cleanup. --days defaults to seven since acknowledgment. Only --apply removes eligible acknowledged sessions. Unsynchronized rows are retained. No unattended purge is enabled.

## Windows Host preview

See [Start here](START-HERE.md#start-the-host) for normal operation. The unsigned executable extracts its runtimes to a temporary directory at launch. Keep free space for extraction and history. Close Host normally before replacing the executable. Removing the EXE leaves the data intact. Keep the entire %LOCALAPPDATA%\LifeAPI\host folder private. DPAPI binds cluster credentials to the Windows profile. PostgreSQL files are unencrypted at rest. Do not assume the Docker backup scripts cover this database.

To build on Windows x64 with Python 3.12, a .venv and Node 24, run from the checkout in PowerShell.

~~~powershell
.venv\Scripts\python -m pip install -r requirements.txt -r apps/windows-agent/requirements.txt -r scripts/deployment/requirements.txt
npm.cmd --prefix apps/dashboard ci
.\scripts\deployment\package-host.ps1
~~~

The script builds standalone Next.js, stages checksum-pinned PostgreSQL from Maven Central and checks the EXE twice before writing dist/Host-SHA256SUMS.txt. Use a clean checkout for releases. See [database notices](docs/host-licenses/SOURCES.md).
