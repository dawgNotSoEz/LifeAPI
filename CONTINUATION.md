Continuing from **Section 25 — Master Instructions for Codex**. Below is the complete implementation directive, including execution protocols, engineering standards, milestone dependencies and final deliverables. Provide this to Codex alongside the preceding technical blueprint.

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

---

# 26. Recommended repository structure

This is the concrete filesystem architecture that Codex should establish.

```text
LifeAPI/
│
├── AGENTS.md
├── README.md
├── ARCHITECTURE.md
├── REQUIREMENTS.md
├── PROJECT_STATUS.md
├── IMPLEMENTATION_PLAN.md
├── DECISIONS.md
├── CHANGELOG.md
├── SECURITY.md
├── PRIVACY.md
├── .env.example
├── .gitignore
├── docker-compose.yml
│
├── apps/
│   ├── windows-agent/
│   │   ├── collectors/
│   │   ├── persistence/
│   │   ├── synchronization/
│   │   ├── recovery/
│   │   ├── security/
│   │   ├── tray/
│   │   └── tests/
│   │
│   ├── mobile/
│   │   ├── android/
│   │   ├── src/
│   │   ├── components/
│   │   ├── screens/
│   │   ├── services/
│   │   └── tests/
│   │
│   ├── browser-extension/
│   │   ├── background/
│   │   ├── popup/
│   │   ├── collectors/
│   │   ├── storage/
│   │   └── tests/
│   │
│   └── dashboard/
│       ├── app/
│       ├── components/
│       ├── features/
│       ├── hooks/
│       ├── services/
│       ├── stores/
│       └── tests/
│
├── backend/
│   ├── api/
│   ├── authentication/
│   ├── devices/
│   ├── ingestion/
│   ├── sessions/
│   ├── database/
│   ├── synchronization/
│   ├── privacy/
│   ├── workers/
│   └── tests/
│
├── intelligence/
│   ├── classification/
│   ├── productivity/
│   ├── doomscrolling/
│   ├── attention/
│   ├── opportunity_cost/
│   ├── reconciliation/
│   ├── goals/
│   ├── patterns/
│   ├── ollama/
│   ├── reports/
│   └── tests/
│
├── packages/
│   ├── event-schemas/
│   ├── api-contracts/
│   ├── shared-types/
│   └── configuration/
│
├── infrastructure/
│   ├── docker/
│   ├── caddy/
│   ├── postgres/
│   ├── backups/
│   └── monitoring/
│
├── scripts/
│   ├── setup/
│   ├── development/
│   ├── deployment/
│   ├── maintenance/
│   └── diagnostics/
│
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── installation/
│   ├── troubleshooting/
│   └── decisions/
│
├── tests/
│   ├── integration/
│   ├── end-to-end/
│   ├── performance/
│   ├── security/
│   └── fixtures/
│
└── .github/
    └── workflows/
```

# 27. Feature prioritization matrix

Not everything needs to exist in the first release. The following prioritization prevents Codex from spending time on advanced features before establishing a reliable data pipeline.

| Feature | MVP | V1.0 | V2.0 |
|---|:---:|:---:|:---:|
| Windows application tracking | Yes | Yes | Yes |
| Android application tracking | Yes | Yes | Yes |
| Offline persistence | Yes | Yes | Yes |
| Crash recovery | Yes | Yes | Yes |
| Central REST API | Yes | Yes | Yes |
| Dashboard | Yes | Yes | Yes |
| Firefox tracking | — | Yes | Yes |
| Cross-device reconciliation | Yes | Yes | Yes |
| Basic doomscrolling detection | Yes | Yes | Yes |
| Native scrolling telemetry | — | Yes | Yes |
| Opportunity cost calculator | Yes | Yes | Yes |
| Goal management | Basic | Full | Full |
| AI daily summaries | — | Yes | Yes |
| Natural-language queries | — | Yes | Yes |
| Focus interventions | — | Yes | Yes |
| Calendar integration | — | — | Yes |
| Health integration | — | — | Yes |
| Location intelligence | — | — | Optional |
| Personal knowledge graph | — | — | Yes |
| MCP server | — | — | Yes |
| Predictive behavioral models | — | — | Yes |
| Automated habit discovery | — | Basic | Advanced |
| Personal digital twin | — | — | Experimental |

# 28. Advanced features worth implementing

These are additional differentiators that extend the project beyond conventional screen-time analytics.

## 28.1 Attention debt

Measure how much additional time is consumed recovering from interruptions, rather than only measuring the interruption itself.

| Activity | Duration |
|---|---:|
| Coding interrupted | — |
| Instagram session | 12 min |
| Unrelated browsing | 8 min |
| Return to coding | — |
| **Total task interruption** | **20 min** |

A five-minute distraction can create a substantially longer interruption. The system should measure the observable time until task resumption, without assuming it can measure your cognitive recovery directly.

## 28.2 Behavioral transition matrix

Identify which activities frequently lead to other activities.

| Starting activity | Next activity | Example probability |
|---|---|---:|
| VS Code | Instagram | 32% |
| Instagram | YouTube | 41% |
| YouTube | Instagram | 27% |
| Gaming | Discord | 65% |
| Instagram | VS Code | 12% |

These are simulated values. Actual probabilities would be derived from your historical activity.

The system could identify recurring distraction loops such as:

```text
Coding
  ↓
Instagram
  ↓
YouTube
  ↓
Discord
  ↓
Instagram
  ↓
Return to coding
```

Technically, this can initially be implemented using **first-order Markov transition matrices** and conditional probability calculations.

## 28.3 Personal behavioral baselines

Instead of comparing your productivity with arbitrary industry standards, compare your current behavior with your own historical baseline.

| Metric | 30-day baseline | Today | Change |
|---|---:|---:|---:|
| Focus time | 3h 20m | 4h 10m | +25% |
| Unplanned consumption | 2h 40m | 1h 15m | −53% |
| Context switches | 120 | 85 | −29% |
| Goal completion | 60% | 85% | +25 pp |

This makes the system more personalized and reduces dependence on arbitrary productivity thresholds.

## 28.4 Behavioral forecasting

Once sufficient historical data exists, introduce predictive models for identifying periods when distraction is more likely.

| Input feature | Example |
|---|---|
| Time of day | 10:30 PM |
| Previous activity | Gaming |
| Recent app switches | 12 |
| Social media usage today | 90 minutes |
| Focus session duration | 45 minutes |
| Historical consumption patterns | Evening increase |

Start with logistic regression and gradient-boosted trees rather than neural networks. They are easier to train, explain and validate against relatively small personal datasets.

## 28.5 Time reallocation engine

Suppose you spend two hours daily on unplanned scrolling and decide to reclaim 60% of that time.

| Period | Potential recovered time |
|---|---:|
| Daily | 1h 12m |
| Weekly | 8h 24m |
| Monthly — 30 days | 36 hours |
| Annually | 438 hours |
| Equivalent eight-hour days | 54.75 days |

The system could recommend distributing those 438 hours across your personal objectives.

| Objective | Allocation | Annual time |
|---|---:|---:|
| Russian language learning | 25% | 109.5 hours |
| React Native development | 30% | 131.4 hours |
| Cybersecurity | 20% | 87.6 hours |
| Personal projects | 15% | 65.7 hours |
| Additional rest or exercise | 10% | 43.8 hours |

These are illustrative projections, not guaranteed outcomes.

## 28.6 Personal activity search engine

Build a searchable historical record of your digital activity.

Example queries:

- What was I doing last Tuesday at 4 PM?
- When did I last work on EmotiGlass?
- How many hours have I spent learning React Native?
- Which application consumes most of my weekends?
- What were my five longest coding sessions this month?
- How has my gaming time changed over the past six months?

Initially, PostgreSQL full-text search and structured filtering are sufficient. Semantic search can be introduced later if necessary.

---

# 29. Recommended resource budget

Given your existing PC, there is no immediate requirement for additional hardware.

| Component | Estimated RAM budget |
|---|---:|
| Windows collector | 30–100 MB |
| FastAPI backend | 100–300 MB |
| PostgreSQL | 150–500 MB |
| Analytics worker | 100–500 MB |
| Next.js dashboard | 150–400 MB |
| Docker/WSL overhead | 500–2,000 MB |
| Reverse proxy | 20–80 MB |
| **Total excluding AI** | **Approximately 1–4 GB** |
| Ollama 3B–8B model | Variable; several GB of RAM/VRAM |

These are planning estimates. Actual consumption depends on configuration, model quantization, workloads and container settings.

Since you also use your desktop for gaming, Codex should implement a **Gaming Mode**.

| Operating mode | Tracking | Synchronization | AI inference |
|---|---|---|---|
| Normal | Enabled | Enabled | On demand |
| Gaming | Enabled | Lightweight | Deferred |
| Energy saving | Enabled | Reduced frequency | Disabled |
| Offline | Enabled | Queued | Optional |
| Private | Paused or filtered | Existing queue only | Disabled |
| Maintenance | Configurable | Enabled | Deferred |

The collector should continue tracking game usage without running expensive analytics or AI inference in the background.

# 30. Project risk assessment

| Risk | Severity | Mitigation |
|---|---|---|
| Samsung background process termination | High | Usage-history reconciliation and gap detection |
| Android scrolling events unavailable | High | Optional accessibility integration and fallback heuristics |
| PC shutdown interrupts synchronization | Medium | Durable local queues |
| Cross-device double-counting | High | Interval-union algorithms |
| Incorrect productivity classifications | High | User feedback and configurable rules |
| AI hallucinations | Medium | Deterministic analytics and evidence validation |
| Sensitive data exposure | Critical | Local-first architecture and scoped authentication |
| Excessive battery consumption | High | Native APIs and batched processing |
| Gaming performance degradation | Medium | Lightweight collection and deferred inference |
| Codex loses project context | High | Persistent documentation and AGENTS.md |
| Firefox signing restrictions | Medium | Documented signing or supported installation route |
| Backend unavailable when PC is off | Medium | Offline mobile persistence |
| Scope creep | High | Milestone-based acceptance gates |

The biggest technical challenge is **reliable Android background telemetry**, not the dashboard, backend or AI.

---

# 31. How you should actually use Codex

Do not paste the blueprint and simply tell Codex to build everything. Give it a persistent specification and let it work through bounded milestones.

### Step 1 — Create the project workspace

Suggested location:

```text
C:\Projects\LifeAPI
```

This is a suggested location, not a mandatory installation path.

### Step 2 — Store the specifications

Save the preceding technical blueprint and master directive as:

```text
LifeAPI/
├── REQUIREMENTS.md
└── AGENTS.md
```

### Step 3 — Open the workspace in Codex

Use the LifeAPI folder as its working directory.

### Step 4 — Provide the initial execution prompt

You are responsible for the complete implementation of LifeAPI.

Read REQUIREMENTS.md and AGENTS.md in their entirety before making any changes.

I am the project owner, not the implementation engineer. You are responsible for writing the code, creating files, configuring dependencies, executing tests, debugging errors and maintaining project documentation.

Begin by inspecting my existing Windows development environment and the current workspace.

Create a detailed implementation plan based on the supplied technical specification. Then execute Milestone 0.

Use sensible engineering defaults for ordinary implementation decisions. Do not ask me to manually write or modify code. Request my involvement only when permissions, physical-device interaction, destructive operations or significant architectural decisions require it.

Maintain PROJECT_STATUS.md, IMPLEMENTATION_PLAN.md and DECISIONS.md throughout development so that future sessions can resume from the exact current project state.

Do not skip tests, fabricate successful results, substitute mock data for working integrations or silently omit requirements.

Complete and verify Milestone 0 before advancing to subsequent milestones.

Start now.

### Step 5 — Resume development in future sessions

When a Codex session ends or its context becomes exhausted, use this prompt in the next session.

Continue development of LifeAPI from its current repository state.

Before making changes, read:

- AGENTS.md
- REQUIREMENTS.md
- PROJECT_STATUS.md
- IMPLEMENTATION_PLAN.md
- DECISIONS.md
- CHANGELOG.md

Inspect the current Git state, existing implementation and test results.

Identify the last verified milestone, unresolved issues and next pending implementation tasks.

Do not recreate existing functionality unnecessarily or introduce architectural changes without justification.

Resolve outstanding blockers, continue the next incomplete milestone, execute the relevant tests and update all persistent project documentation.

Maintain the original project requirements, privacy guarantees and engineering standards.

---

# 32. Final product vision

| Attribute | Specification |
|---|---|
| Project name | LifeAPI |
| Product name | LifeOS |
| Project domain | Personal informatics and behavioral intelligence |
| Architecture | Local-first distributed telemetry |
| Platforms | Windows, Android, Firefox, Web |
| Backend | Python and FastAPI |
| Database | PostgreSQL and SQLite |
| AI | Local Ollama inference |
| Mobile | React Native and Kotlin |
| Frontend | Next.js and TypeScript |
| Recurring software cost target | ₹0 |
| Primary differentiator | Cross-device behavioral intelligence |
| Flagship feature | Doomscrolling and opportunity cost analysis |
| Development approach | Codex-driven implementation |
| Long-term vision | Programmable personal digital twin |

## Project evaluation

| Evaluation criterion | Rating |
|---|---:|
| Technical complexity | 9/10 |
| Portfolio value | 9.5/10 |
| Personal usefulness | 10/10 |
| Full-stack engineering exposure | 10/10 |
| Cybersecurity relevance | 9/10 |
| AI integration potential | 9/10 |
| Extensibility | 10/10 |
| Feasibility | 8/10 |
| Originality of combined implementation | 8.5/10 |

These are subjective engineering assessments, not externally validated ratings.

## Decisions and limitations to verify

I have selected several architectural defaults without requiring your approval for each one:

- Your desktop acts as the central server.
- All core functionality operates without paid services.
- Android tracking does not require root access.
- Firefox is the initial supported browser.
- AI inference remains local.
- Productivity and doomscrolling scores are configurable behavioral estimates.
- Privacy takes precedence over unrestricted surveillance.
- Advanced physical-world tracking is deferred to future releases.

No code has been implemented or tested yet. Android API compatibility, Firefox extension distribution, Docker availability and actual resource consumption must be verified by Codex during implementation.

**The long-term objective of LifeAPI is to make your digital life observable, measurable, queryable and actionable through a single personal intelligence infrastructure—not merely to count how many hours you spend looking at a screen.**