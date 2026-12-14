# Decisions · 2026-12-14

- Follow AGENTS.md §8 for milestone order and CONTINUATION.md §26 for directories to avoid duplicate collector trees. Keep the blueprint as the technical specification.
- Generate JSON Schema from Pydantic v2 so schema drift fails tests. Separate received events to prevent client-assigned receipt times. Bound counters to JavaScript safe integers for lossless transport.
- Use PostgreSQL 16 Alpine for local development. The major tag follows patch updates. Use a named volume for persistence and bind only to loopback.
