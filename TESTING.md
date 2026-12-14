# Verification

Run scripts/setup/foundation.ps1 for the full check. It verifies Python, dependency consistency, lint, formatting, pytest, Compose readiness and a TCP password-authenticated SQL query. The GitHub Actions workflow repeats these checks on Ubuntu.

After intentional schema changes run .venv\\Scripts\\python -m packages.events and review the JSON diff. Breaking changes require a new version. Use python -m pytest -q in the virtual environment for quick regression checks.

With PostgreSQL running and Windows collector dependencies installed, run python -m scripts.diagnostics.live_sync from an active Windows desktop with the collector stopped. It creates and removes a random test schema, runs a temporary API and collector, verifies paired replay and leaves the development tables untouched.

From apps/dashboard run npm test, npm run build and npm run check. Install the headless test browser with npx playwright install chromium --only-shell. From the project root use python -m scripts.diagnostics.live_sync --dashboard for a temporary, real activity end-to-end check with PostgreSQL. Two unauthenticated device reads are expected before login and after logout.

The Android build script runs TypeScript checks, Kotlin JUnit tests, assembles the ARM64 preview, validates its signature and checks launch metadata, selected permissions and the JS bundle. A build cannot verify real usage event accuracy, WorkManager behavior, battery use or network recovery on Samsung firmware. Record those separately using the mobile README checklist.

Run python -m scripts.diagnostics.https with .tools/caddy.exe for loopback TLS validation. The diagnostic generates a temporary certificate and starts a local upstream and Caddy only for the test. With Docker running, python -m scripts.diagnostics.restore creates an isolated 256 MiB disposable PostgreSQL container and checks restore integrity, credential exclusion and a second snapshot from the restored database. The script stops its own container on exit.
