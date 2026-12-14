# Decisions · 2026-12-14

- Follow AGENTS.md §8 for milestone order and CONTINUATION.md §26 for directories to avoid duplicate collector trees. Keep the blueprint as the technical specification.
- Generate JSON Schema from Pydantic v2 so schema drift fails tests. Separate received events to prevent client-assigned receipt times. Bound counters to JavaScript safe integers for lossless transport.
- Use PostgreSQL 16 Alpine for local development. The major tag follows patch updates. Use a named volume for persistence and bind only to loopback.

## Mobile preview

Target ARM64 only for the initial Galaxy A36 build. Limit Gradle and Metro workers to one. The developer preview embeds the JS bundle and uses a separate package ID and debug signature. The production release requires an independent signing key. The owner explicitly deferred real Galaxy A36 verification while development proceeds.
