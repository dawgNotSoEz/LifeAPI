# Verification

Run scripts/setup/foundation.ps1 for the full check. It verifies Python, dependency consistency, lint, formatting, pytest, Compose readiness and a TCP password-authenticated SQL query. The GitHub Actions workflow repeats these checks on Ubuntu.

After intentional schema changes run .venv\\Scripts\\python -m packages.events and review the JSON diff. Breaking changes require a new version. Use python -m pytest -q in the virtual environment for quick regression checks.

With PostgreSQL running and Windows collector dependencies installed, run python -m scripts.diagnostics.live_sync from an active Windows desktop with the collector stopped. It creates and removes a random test schema, runs a temporary API and collector, verifies paired replay and leaves the development tables untouched.

From apps/dashboard run npm test, npm run build and npm run check. Install the headless test browser with npx playwright install chromium --only-shell. From the project root use python -m scripts.diagnostics.live_sync --dashboard for a temporary, real activity end-to-end check with PostgreSQL. Two unauthenticated device reads are expected before login and after logout.

The Android build script runs TypeScript checks, Kotlin JUnit tests, assembles the ARM64 preview, validates its signature and checks launch metadata, selected permissions and the JS bundle. A build cannot verify real usage event accuracy, WorkManager behavior, battery use or network recovery on Samsung firmware. Record those separately using the mobile README checklist.

Run python -m scripts.diagnostics.https with .tools/caddy.exe for loopback TLS validation. The diagnostic generates a temporary certificate and starts a local upstream and Caddy only for the test. With Docker running, python -m scripts.diagnostics.restore creates an isolated 256 MiB disposable PostgreSQL container and checks restore integrity, credential exclusion and a second snapshot from the restored database. The script stops its own container on exit.
## Isolated recovery check without Docker

With a trusted PostgreSQL 16 binary directory, run
`python -m scripts.diagnostics.native_restore PATH_TO_BIN` from the checkout.
On this PC the optional pgserver 0.1.4 wheel installed with pip --no-deps
--target .tools/pg-test provides .tools/pg-test/pgserver/pginstall/bin.
The diagnostic creates a temporary cluster on a random loopback port
with SCRAM and 16 MiB shared buffers. It uses synthetic rows exclusively.
The Windows test adapter briefly writes unencrypted synthetic dumps in
temporary directories to avoid binary pipe incompatibility. Never use the
adapter for personal archives. Run the Docker diagnostic separately for
production transport coverage. The native check also migrates a fresh
application database and exercises a daily snapshot through an in-process
API. It checks restored activity, rejection of stale credentials, fresh
login, token rotation, duplicate replay and a subsequent collector upload.

## Dashboard session recovery

Build apps/dashboard with npm run build and install the Playwright Chromium
headless shell in that directory. From the repository root run
`python -m scripts.diagnostics.dashboard_auth`. This uses an isolated SQLite
database, a disposable owner and loopback servers. It checks HttpOnly login,
rejection of opaque origins, cookie removal after normal and failed server
logout, and the remaining server session after an injected 503.

## Windows host

After staging dependencies per DEPLOYMENT.md, run .venv\Scripts\python -m pytest tests -k host and .venv\Scripts\python -m scripts.deployment.host --self-check. The latter starts an isolated database with a generated owner password, checks the web and direct login routes, then restarts and verifies persistence. The packaged --self-check does the same and writes a sibling .check.log on failure. Keep diagnostics private. Windows integrations skip when platform or staged binaries are unavailable.

## Dashboard walkthrough

After staging the Windows host, install the Playwright Chromium headless shell in apps/dashboard with `npx playwright install --only-shell chromium`. From the repository root run `.venv\Scripts\python -m scripts.diagnostics.host_dashboard`. This creates a temporary PostgreSQL cluster, owner and three test devices, posts deterministic activity through the API and exercises the production web build in Chromium. Stop any packaging job that refreshes the staged PostgreSQL files before testing. Set LIFEAPI_TEST_SCREENSHOTS=1 to keep local screenshots of the isolated account under .tools. The separate scripts.diagnostics.dashboard_auth check simulates a logout outage.
