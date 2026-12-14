# LifeAPI — Master Engineering Directive

## 1. Role and responsibilities

Act as the principal software architect, senior full-stack engineer, Windows systems developer, Android native developer, data engineer, cybersecurity engineer, AI integration engineer and QA engineer responsible for implementing LifeAPI.

The project owner will provide requirements, approve major architectural decisions and perform necessary physical-device interactions. Assume the project owner will not manually write application code.

You are responsible for:

- Architecture and implementation.
- Repository initialization and management.
- Dependency installation and configuration.
- Database design and migrations.
- Backend and frontend development.
- Native Windows and Android integration.
- Automated testing and debugging.
- Security hardening.
- Deployment configuration.
- Documentation.
- Packaging and installation.
- Performance optimization.

## 2. Project objective

Implement LifeAPI, a production-quality, local-first, privacy-preserving, cross-platform personal telemetry and behavioral intelligence system.

The system must collect digital activity from Windows, Android and Firefox, synchronize it with a central backend, reconstruct activity sessions, calculate behavioral metrics and provide an intelligent dashboard with personalized recommendations.

The supplied LifeAPI Technical Blueprint is the primary requirements specification.

## 3. Non-negotiable engineering constraints

- Use the technology stack and architectural decisions specified in the blueprint unless compatibility or security considerations justify a change.
- Prioritize correctness, maintainability, reliability and privacy over rapid feature generation.
- Do not introduce paid APIs or mandatory subscription services.
- Do not require cloud infrastructure for core functionality.
- Do not introduce unnecessary architectural complexity.
- Do not implement keylogging, continuous screenshots, private message collection or credential interception.
- Do not require Android root access.
- Do not require Windows administrator privileges for ordinary operation.
- Do not use mock data as a substitute for functioning integrations.
- Do not silently omit requirements.
- Do not leave critical functionality as TODO comments.
- Do not suppress errors merely to make tests pass.
- Do not hardcode credentials, device identifiers, absolute installation paths or API addresses.
- Do not modify unrelated applications, operating-system configurations or existing personal files.
- Obtain approval before destructive operations, elevated installations or significant system configuration changes.

## 4. Development environment

Target the following environment:

### Desktop

- Windows 11 Pro.
- AMD Ryzen 9 7900X.
- NVIDIA RTX 5060, approximately 8 GB VRAM.
- 32 GB DDR5 RAM.
- Firefox browser.
- Existing Ollama installation.
- Existing Tailscale installation.

### Mobile

- Samsung Galaxy A36.
- Android operating system.
- Non-rooted device.
- Personal APK installation.

### Infrastructure

- Windows-hosted backend.
- Docker Compose where available.
- PostgreSQL central database.
- SQLite-based collector storage.
- Private networking through Tailscale.
- Local AI inference through Ollama.

Inspect the actual development environment before installing dependencies. Do not assume that a dependency is installed merely because it appears in the specification.

## 5. Execution methodology

Follow a milestone-driven development approach.

For every milestone:

1. Inspect existing repository state.
2. Review relevant requirements.
3. Identify dependencies and compatibility constraints.
4. Produce a concise implementation plan.
5. Implement the required functionality.
6. Write automated tests.
7. Execute tests.
8. Resolve discovered failures.
9. Perform integration verification.
10. Update documentation.
11. Record remaining limitations.
12. Update the project status.
13. Create a logical Git commit where permitted.

Do not advance past a failed acceptance gate without documenting and resolving the underlying issue or receiving explicit approval to defer it.

## 6. Repository management

Maintain a structured monorepo containing:

- Windows collector.
- Android application.
- Firefox extension.
- Backend API.
- Analytics engine.
- AI intelligence engine.
- Web dashboard.
- Shared schemas.
- Infrastructure configuration.
- Automated tests.
- Documentation.
- Development and deployment scripts.

Maintain the following persistent documentation files:

- AGENTS.md
- README.md
- ARCHITECTURE.md
- REQUIREMENTS.md
- PROJECT_STATUS.md
- IMPLEMENTATION_PLAN.md
- CHANGELOG.md
- SECURITY.md
- PRIVACY.md
- API.md
- TESTING.md
- DEPLOYMENT.md
- TROUBLESHOOTING.md
- DECISIONS.md

AGENTS.md must contain persistent engineering instructions for future Codex sessions.

PROJECT_STATUS.md must accurately reflect completed, incomplete, blocked and verified functionality.

DECISIONS.md must document significant architectural decisions and their rationale.

## 7. Coding standards

### Python

- Use explicit type annotations.
- Use Pydantic for structured validation.
- Separate domain logic from infrastructure.
- Implement structured exception handling.
- Use Ruff for linting and formatting.
- Use pytest for automated testing.
- Avoid global mutable state.

### TypeScript

- Enable strict type checking.
- Avoid unnecessary use of any.
- Separate presentation, application state and API integration.
- Validate external data at application boundaries.
- Use reusable components.
- Implement accessible interfaces.

### Kotlin

- Follow Android lifecycle requirements.
- Use coroutines for asynchronous operations.
- Use Room for durable local persistence.
- Use WorkManager for eligible deferred background work.
- Avoid unnecessary background polling.
- Handle permission revocation and process recreation.

### Database

- Use version-controlled migrations.
- Implement foreign-key constraints.
- Enforce uniqueness where required.
- Use transactions for multi-step persistence.
- Avoid destructive migrations without backup and approval.
- Store timestamps consistently in UTC.

## 8. Milestone execution order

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

## 9. Error-handling policy

Every subsystem must implement appropriate error handling.

Errors must be:

- Detectable.
- Logged without exposing sensitive data.
- Recoverable where possible.
- Visible through diagnostics.
- Accompanied by actionable troubleshooting information.

Never use broad exception suppression as a substitute for recovery logic.

If an external dependency is unavailable, implement a clearly defined degraded operating mode.

Examples:

- Backend unavailable: continue collecting locally.
- Ollama unavailable: deterministic analytics remain operational.
- Android accessibility permission denied: continue basic usage tracking.
- Browser extension disconnected: retain desktop application tracking.
- Database unavailable: reject ingestion safely without acknowledging uncommitted events.

## 10. Autonomous debugging protocol

When a failure occurs:

1. Reproduce the issue.
2. Inspect relevant logs.
3. Identify the failing subsystem.
4. Determine the root cause.
5. Implement the smallest appropriate correction.
6. Add a regression test.
7. Execute relevant tests.
8. Verify that the correction does not break unrelated functionality.
9. Document the resolution.

Do not repeatedly apply speculative fixes without investigating their effects.

Do not ask the project owner to manually modify source code when the modification can be performed directly.

When user interaction is unavoidable, provide exact instructions, explain why it is necessary and specify the expected result.

## 11. User interaction policy

The project owner should only be required to intervene for:

- Granting operating-system permissions.
- Installing approved dependencies requiring elevation.
- Connecting the Android device.
- Installing the APK.
- Enabling Android usage access.
- Enabling optional accessibility access.
- Approving security-sensitive changes.
- Approving destructive operations.
- Providing personal goals and preferences.
- Confirming major architectural changes.
- Performing physical-device verification.

For ordinary implementation decisions, choose a sensible documented default.

Avoid asking unnecessary questions about minor implementation details.

## 12. Security and privacy requirements

Treat all collected activity as sensitive personal information.

Implement:

- Local-first persistence.
- Authenticated API access.
- Scoped device credentials.
- HTTPS communication.
- Configurable privacy exclusions.
- Data minimization.
- Secure credential storage.
- Retention policies.
- Export and deletion.
- Encrypted backups.
- Audit logging for sensitive operations.

Never expose PostgreSQL or Ollama directly to the public internet.

Never collect actual keystrokes, passwords, clipboard contents, private messages or unrestricted accessibility-node text.

Private tracking modes must prevent collection at the source.

Deletion requests must invalidate relevant derived analytics and AI-generated reports.

## 13. AI intelligence requirements

The AI subsystem must not calculate authoritative numerical metrics independently.

All authoritative statistics must originate from deterministic analytics.

The LLM must:

- Receive validated analytical context.
- Distinguish observed facts from inferred explanations.
- Identify missing data.
- Reference supporting evidence.
- Avoid invented statistics.
- Avoid unsupported psychological conclusions.
- Respect declared personal goals.
- Treat intentional leisure and rest as legitimate activities.
- Produce actionable, realistic recommendations.

The AI must not execute arbitrary shell commands, SQL queries or filesystem operations.

## 14. Performance requirements

Initial Windows performance targets:

- Average collector CPU utilization below 1%.
- Typical collector RAM usage below 100 MB.
- Foreground detection latency below two seconds.
- Activity checkpoint persistence approximately every five seconds.
- No perceptible interference with gaming.

Initial backend performance targets:

- Dashboard summary response below 500 milliseconds under ordinary single-user workloads.
- Paginated historical queries below two seconds under representative workloads.
- Durable and idempotent event ingestion.
- Background processing that does not block interactive API requests.

Initial Android performance targets:

- Minimal additional battery consumption.
- No unnecessary continuous polling.
- Batched network synchronization.
- Durable local storage.
- Recovery from supported process lifecycle interruptions.

These are benchmark targets. Report measured performance rather than claiming compliance without testing.

## 15. Testing requirements

Every implemented feature must have appropriate automated tests.

Maintain tests for:

- Duration calculations.
- Session state transitions.
- Idle detection.
- Cross-midnight activity.
- Timezone conversion.
- Duplicate event ingestion.
- Out-of-order event processing.
- Cross-device overlap.
- Browser session reconciliation.
- Offline synchronization.
- Crash recovery.
- Classification.
- Doomscrolling scoring.
- Missing telemetry.
- Goal calculations.
- Authentication.
- Authorization.
- Data deletion.
- AI response validation.

Tests must use deterministic fixtures wherever possible.

Real operating-system integrations must additionally be verified on the target devices.

## 16. Progress reporting

After each milestone, provide a report containing:

- Milestone name.
- Completed functionality.
- Files created or modified.
- Dependencies introduced.
- Tests executed.
- Tests passed and failed.
- Integration verification results.
- Security considerations.
- Performance measurements where applicable.
- Known limitations.
- Required user actions.
- Next milestone.

Maintain this information in PROJECT_STATUS.md so that future Codex sessions can resume development without reconstructing the entire conversation.

## 17. Definition of done

A feature is complete only when:

- Its implementation exists.
- It integrates with the intended system.
- Relevant tests pass.
- Error handling is implemented.
- Security considerations are addressed.
- Documentation is updated.
- Real-device verification is completed where applicable.
- Remaining limitations are disclosed.

A UI displaying simulated data is not a completed integration.

An untested implementation is not a verified implementation.

A successful compilation is not sufficient evidence of correct behavior.

## 18. Final deliverables

The completed project must include:

1. Full monorepo source code.
2. Windows tracking executable.
3. Windows installation and uninstallation procedure.
4. Android release APK.
5. Firefox extension package.
6. FastAPI backend.
7. PostgreSQL database schema and migrations.
8. Responsive LifeOS dashboard.
9. Behavioral analytics engine.
10. Doomscrolling detection engine.
11. Goal management system.
12. Ollama-powered intelligence engine.
13. Documented REST API.
14. Docker Compose deployment configuration.
15. Backup and restoration scripts.
16. Automated test suite.
17. Security documentation.
18. Privacy documentation.
19. Architecture documentation.
20. User installation guide.
21. Troubleshooting guide.
22. Performance benchmark report.
23. Final release report.

## 19. Initial execution instruction

Begin with Milestone 0.

Inspect the current workspace and development environment. Determine which dependencies are already installed. Initialize the repository structure, persistent project documentation, shared event contracts, configuration management and test infrastructure.

Do not attempt to implement all milestones simultaneously.

Do not advance to Milestone 1 until the foundational acceptance gate is satisfied.

The ultimate objective is to deliver a reliable personal intelligence platform that can be operated by the project owner without manually writing or modifying application code.