# Local development

Run the README setup from a trusted checkout. Compose publishes PostgreSQL on loopback port 5432 by default. Change POSTGRES_PORT in .env for conflicts. The lifeapi_database volume survives docker compose stop. Run docker compose up -d --wait to resume.

Only development is supported. Production deployment requires scoped credentials, HTTPS, retention controls and verified backup restoration in M10.

## M2 · loopback development

From the repository root run setup again after dependencies change. Use a fresh development database. In PowerShell with the project virtual environment active run

    python -m backend.database.connect
    python -m backend.authentication.owner
    python -m uvicorn backend.api.main:create_app --factory --no-access-log

Create the single owner once with a unique password of at least 14 characters. Start the Windows collector once to create its SQLite database. In a second activated terminal set $base to the printed loopback origin with /api/v1 appended, then run

    python -m apps.windows-agent.sync $base --action pair
    python -m apps.windows-agent.sync $base --action watch

Use rotate in place of pair for an existing device. The watch process retries network failures and stops for authorization errors. Stop it with Ctrl+C. Keep the server local until TLS, rate limiting, least privilege and retention are verified.

Optional reporting uses LIFEAPI_OLLAMA_URL and LIFEAPI_OLLAMA_MODEL from the backend environment. Leave the URL unset for deterministic reports. Use a numeric loopback origin and a locally installed model supporting JSON schema. The backend never pulls a model automatically.
