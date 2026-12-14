# Architecture

M0 contains a Python validation boundary in packages/events.py, generated JSON contracts and a standalone PostgreSQL development service. No tables or API processes are installed.

Planned flow follows BLUEPRINT.md §2. Windows SQLite, Android Room and Firefox local buffers retain events until the FastAPI ingestion transaction commits. PostgreSQL enforces event identity. Session reconstruction feeds deterministic analytics, then the dashboard and optional local Ollama reports. The dashboard will access data through authenticated endpoints.

## Implemented data path

The native Windows tray process samples one foreground executable each second. Its SQLite WAL database commits the final segment and the queue insertion together. The sync worker uses current-user DPAPI and a separate connection. Server-side SQLAlchemy transactions authenticate devices, validate ownership and insert raw events together with derived application intervals. Next.js limits its cookie-authenticated proxy to owner reads, login, logout and revocation. The API remains the authorization boundary.

The Android app uses Usage Events, Room and WorkManager. The state cursor and new observations commit together. The cursor advances from opt-in or resume, with no retrospective ingestion during pauses. Android Keystore protects credentials. Delayed or missing observations do not imply deliberate inactivity.
