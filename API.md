# Event contract v1

Collectors submit Event.v1.json from packages/event-schemas. Only the ingestion service assigns received_at, producing ReceivedEvent.v1.json. Preserve event_id across retries. Sequence numbers order one collector's events. Send RFC 3339 UTC times and the device IANA timezone. Use nonnegative integer milliseconds. Omit unknown durations or use null.

Pydantic also checks UTC offsets and timezone existence beyond JSON Schema validation. Metadata is an extensibility field. Each collector must allowlist its contents before emitting events. No HTTP routes are live. Planned endpoints are in BLUEPRINT.md §10.

## M2 · local API

The live routes are listed in the running server's /docs. Prefix routes with /api/v1. POST /auth/login with a JSON password field to obtain an eight-hour bearer token. Refresh rotates the session. Logout invalidates it. The single owner can list, pair, revoke or rotate devices and query /events and /activity/sessions with offset and limit (1–500). /collectors/status and /sync/status expose device last-seen timestamps.

Only a paired device token can POST /collectors/heartbeat or /events/batch. The events array accepts 1–500 items within a 1 MiB request. An acknowledged list is returned only after the transaction commits. Reusing an event ID with different data fails the batch. The Windows worker maps its provisional user ID to the authenticated owner on upload. Completed sessions derive start time from end time minus duration. Other event types are retained for later processors.

GET /activity/websites accepts owner authentication, offset, limit (1–500), optional timezone-aware start and end, and a Windows parent device UUID in device. The range selects intersections before pagination. Responses retain the parent-clipped interval, so callers clip it to the selected day. Browser events can arrive first. Website intervals are separate from app totals.

M6 adds GET /analytics/attention with UTC start, end and optional device. Results include the previous equal-length period. Observed fraction measures known active time divided by the selected window, not collector uptime. GET and POST /analytics/classification support owner categories and app corrections. Omit app to add a category. A correction applies across all dates.

GET /analytics/consumption requires start and end and accepts device. POST /analytics/preferences accepts reminders, cooldown_minutes, reduction and six weights totaling 100. POST /analytics/feedback stores intentional, unplanned or clear for a session. Feedback and corrections are owner-scoped.

GET /goals returns plans, measured progress, remaining time, reallocation suggestions and score components. POST /goals creates or updates a plan by ID. Supply start and deadline with timezone offsets. Kind can be goal, focus or rest. POST /goals/weights accepts four nonnegative integer values totaling 100 for completion, focus, intent and recovery.

POST /intelligence/report accepts anchor (ISO date), timezone (IANA), period (daily, weekly, monthly) and question. Weeks begin Monday. Only precomputed aggregates and the question go to the configured loopback Ollama server. The report identifies the model or deterministic fallback and lists data limitations.
