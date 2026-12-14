# Architecture

M0 contains a Python validation boundary in packages/events.py, generated JSON contracts and a standalone PostgreSQL development service. No tables or API processes are installed.

Planned flow follows BLUEPRINT.md §2. Windows SQLite, Android Room and Firefox local buffers retain events until the FastAPI ingestion transaction commits. PostgreSQL enforces event identity. Session reconstruction feeds deterministic analytics, then the dashboard and optional local Ollama reports. The dashboard will access data through authenticated endpoints.
