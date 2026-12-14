# Milestone 0 · Foundation accepted · 2026-12-14

A clean export of the Git index installed requirements.txt in a fresh Python 3.12 virtual environment and passed dependency, lint, format and contract checks. The main workspace repeated these checks with live PostgreSQL. Both runs passed 16 tests with zero failures.

## Delivered

- Git monorepo with component directories, original blueprint, directive, continuation, implementation plan and operating guides.
- packages/events.py and two generated v1 JSON schemas covering 24 event types. Tests check serialization, schema drift, invalid inputs, server ownership of receipt times and local credential handling.
- packages/configuration/setup.py, .env.example, docker-compose.yml, scripts/setup/foundation.ps1 and scripts/diagnostics/database.py. Generated credentials remain untracked. The development service is bound to 127.0.0.1 on port 5432.
- pyproject.toml, requirements.txt, tests/test_foundation.py and .github/workflows/foundation.yml. Dependencies include Pydantic, pydantic-settings, tzdata, pytest and Ruff.

## Environment and verification

Git 2.54, Python 3.12.7, Node 24.18, Docker Engine 29.10.1 and Compose 5.1.4 detected. Firefox and Tailscale present. adb and Ollama were absent from PATH. Recheck availability at M4 and M9.

Docker initially returned HTTP 500 during startup. After the engine became ready, Compose pulled PostgreSQL 16 Alpine, reported healthy and returned the expected database and role over authenticated TCP. The verification script passed again on the existing volume.

Hosted CI has not run. No telemetry, backend endpoints, application tables, dashboard or performance benchmarks exist yet. No owner action required for M0.

## Next

M1 Windows collector per AGENTS.md §8. Start with privacy exclusions, foreground and idle observations, then session transitions and SQLite checkpoints. Verify real activity and forced-termination recovery before synchronization.
