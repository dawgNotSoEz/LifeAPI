# Decisions · 2026-12-14

- Follow AGENTS.md §8 for milestone order and CONTINUATION.md §26 for directories to avoid duplicate collector trees. Keep the blueprint as the technical specification.
- Generate JSON Schema from Pydantic v2 so schema drift fails tests. Separate received events to prevent client-assigned receipt times. Bound counters to JavaScript safe integers for lossless transport.
- Use PostgreSQL 16 Alpine for local development. The major tag follows patch updates. Use a named volume for persistence and bind only to loopback.

## Mobile preview

Target ARM64 only for the initial Galaxy A36 build. Limit Gradle and Metro workers to one. The developer preview embeds the JS bundle and uses a separate package ID and debug signature. The production release requires an independent signing key. The owner explicitly deferred real Galaxy A36 verification while development proceeds.

Attention v1 uses a sweep over half-open intervals. Overlapping devices contribute once to unique time. Ambiguous periods stay unknown. Exclude runs below five seconds and named transient system surfaces from switching metrics. Only transitions within 30 seconds are counted. Deep work is owner-labeled. The 0–100 fragmentation heuristic weights switches per hour capped at 30 (50%), fraction below one minute (30%) and median duration below five minutes (20%). No qualifying runs yields no score. These are engineering defaults, not validated assessments.

Consumption v1 uses the blueprint weights. Duration saturates at 45 minutes, scroll counts at 120, reopens at four in one hour and rapid transitions at six short intervals in ten minutes. Missing contributions are not redistributed. Fewer than two positive signals yields Unknown. An intentional response suppresses the estimate. Reduction defaults to 25% only on explicitly unplanned activity. Reminder cooldown defaults to two hours.

Goal progress counts the union of matched app time within each schedule. Overlap with a nonmatching app is ambiguous. Estimated intervals are excluded. Focus consistency uses the longest matched run relative to the shorter of target and 25 minutes. Intent is matched time over unambiguous activity. Recovery decreases linearly over 15 minutes after a measured interruption. Missing components have their weights redistributed. Rest and missing activity are unscored. Scores are heuristic.

## Separate Windows Host

Keep the heavier web and database processes optional for people using only the monitor. Bind one loopback socket before initialization and route the dashboard through FastAPI. This gives collectors a stable API address while internal ports can change. One Windows profile owns one database, even across port changes. The phone field formats an existing private HTTPS origin. Host leaves DNS, firewall, Tailscale and certificates untouched.
