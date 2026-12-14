# Verification

Run scripts/setup/foundation.ps1 for the full check. It verifies Python, dependency consistency, lint, formatting, pytest, Compose readiness and a TCP password-authenticated SQL query. The GitHub Actions workflow repeats these checks on Ubuntu.

After intentional schema changes run .venv\\Scripts\\python -m packages.events and review the JSON diff. Breaking changes require a new version. Use python -m pytest -q in the virtual environment for quick regression checks.
