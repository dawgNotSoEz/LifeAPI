# Local development

Run the README setup from a trusted checkout. Compose publishes PostgreSQL on loopback port 5432 by default. Change POSTGRES_PORT in .env for conflicts. The lifeapi_database volume survives docker compose stop. Run docker compose up -d --wait to resume.

Only development is supported. Production deployment requires scoped credentials, HTTPS, retention controls and verified backup restoration in M10.
