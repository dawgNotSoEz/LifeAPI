# Implementation plan

Execute each stage in order. For each gate record automated checks, integration evidence, limitations and recovery steps in PROJECT_STATUS.md before proceeding. See AGENTS.md for engineering rules.

### Milestone 0 — Foundation

Implement:

- Repository initialization.
- Environment validation.
- Dependency configuration.
- Shared event schemas.
- Project documentation.
- Docker Compose development environment.
- Basic CI pipeline.
- Test infrastructure.
- Configuration management.

Acceptance gate:

The repository can be initialized reproducibly, dependencies resolve successfully and foundational tests pass.

### Milestone 1 — Windows collector

Implement:

- Foreground application detection.
- Active-window identification.
- Idle detection.
- Session state machine.
- Sleep and wake handling.
- Lock and unlock handling.
- Local SQLite persistence.
- Crash recovery.
- System tray controls.
- Configurable privacy exclusions.
- Local activity export.

Acceptance gate:

Real Windows activity is collected, persisted and recoverable after unexpected process termination.

### Milestone 2 — Backend and synchronization

Implement:

- FastAPI backend.
- PostgreSQL database.
- Authentication.
- Device pairing.
- Device credentials.
- Event ingestion.
- Batch acknowledgment.
- Idempotent synchronization.
- Session reconstruction.
- Offline queue handling.
- Collector health monitoring.

Acceptance gate:

The Windows collector can upload real activity to the backend, and duplicate submissions do not create duplicate records.

### Milestone 3 — Web dashboard

Implement:

- Authentication interface.
- Daily overview.
- Activity timeline.
- Application breakdown.
- Hourly activity distribution.
- Date-range filtering.
- Device management.
- Tracking health.
- Data export.
- Responsive dark-mode interface.

Acceptance gate:

The dashboard displays real collected activity retrieved through authenticated backend APIs.

### Milestone 4 — Android collector

Implement:

- React Native application.
- Kotlin telemetry integration.
- Usage access onboarding.
- Application usage collection.
- Screen-state collection.
- Room persistence.
- Background synchronization.
- Usage-history reconciliation.
- Tracking-gap detection.
- Local daily activity summary.
- Signed APK build configuration.

Acceptance gate:

The Android application collects real usage data, preserves it while offline and synchronizes it when the backend becomes available.

### Milestone 5 — Browser collector

Implement:

- Firefox extension.
- Active-tab monitoring.
- Domain-level session tracking.
- Browser focus detection.
- Private browsing exclusion.
- Durable event buffering.
- Backend synchronization.
- Desktop-browser session correlation.

Acceptance gate:

Browser activity correctly enriches desktop sessions without double-counting time.

### Milestone 6 — Behavioral analytics

Implement:

- Application classification.
- Category management.
- Cross-device interval reconciliation.
- Focus metrics.
- Context-switch detection.
- Attention fragmentation.
- Historical comparisons.
- Tracking coverage.
- User classification corrections.

Acceptance gate:

Analytical calculations produce correct results against deterministic test datasets and real collected activity.

### Milestone 7 — Doomscrolling intelligence

Implement:

- Optional Android accessibility integration.
- Aggregated scrolling telemetry.
- Repeated application reopening detection.
- Passive consumption detection.
- Behavioral risk scoring.
- Evidence coverage calculation.
- User feedback.
- Configurable interventions.
- Opportunity cost calculation.

Acceptance gate:

The system identifies supported consumption patterns, explains its evidence and correctly handles missing telemetry.

### Milestone 8 — Goals and intentional activity

Implement:

- Goal creation and management.
- Goal schedules.
- Focus sessions.
- User-declared intentions.
- Goal progress tracking.
- Intent versus action analysis.
- Personalized time-reallocation suggestions.
- Configurable productivity scoring.

Acceptance gate:

The system accurately compares declared objectives with measured activity without automatically treating recreation as wasted time.

### Milestone 9 — AI intelligence

Implement:

- Ollama connectivity.
- Analytical tool registry.
- Structured prompt construction.
- Natural-language activity queries.
- Daily reports.
- Weekly reports.
- Monthly reports.
- Evidence-backed recommendations.
- AI output validation.
- Graceful degradation when Ollama is unavailable.

Acceptance gate:

AI-generated responses are grounded in validated analytical results and clearly identify uncertainty.

### Milestone 10 — Security and deployment

Implement:

- HTTPS configuration.
- Scoped device credentials.
- Token rotation.
- Secure credential storage.
- Backup and restoration.
- Retention policies.
- Privacy deletion.
- Windows executable packaging.
- Android release APK.
- Firefox installation procedure.
- Installation and uninstallation scripts.
- Deployment documentation.

Acceptance gate:

The complete system can be installed, operated, backed up and restored using documented procedures.

### Milestone 11 — Final verification

Execute:

- End-to-end integration tests.
- Real-device Android testing.
- Windows resource benchmarks.
- Network interruption testing.
- Crash recovery testing.
- Security regression testing.
- Database restoration testing.
- Dashboard usability testing.
- Long-duration tracking verification.

Produce a final release report documenting verified functionality, performance measurements and known limitations.


