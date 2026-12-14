# Development security

Setup creates a random password in an ignored .env file once. Protect the checkout and Docker access. Avoid sharing expanded Compose configuration, logs containing credentials or database volumes. Use docker compose config -q for validation.

The development role initializes PostgreSQL with administrative privileges. Provision separate least-privilege runtime credentials before backend deployment. Keep database and Ollama ports private. Report suspected disclosures privately to the owner.

M2 stores Argon2id owner hashes and digests of random bearer tokens. The Windows credential is protected by current-user DPAPI, bound to the API base URL. Separate agent and sync processes let collection continue offline. Local SQLite and exports are plaintext. HTTP development is restricted to loopback by the sync client. Never expose the development server to other hosts.
