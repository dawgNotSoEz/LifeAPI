# **LifeAPI — Complete Technical Blueprint**

**Project name:** LifeAPI\
**Product name:** LifeOS\
**Project type:** Cross-platform personal telemetry, behavioral analytics and AI-powered life intelligence platform\
**Target platforms:** Windows, Android, Web\
**Development methodology:** AI-assisted, modular, specification-driven development\
**Primary development agent:** Codex\
**Deployment model:** Self-hosted, local-first, privacy-first\
**Operating cost target:** ₹0 in recurring software and API fees

This blueprint is designed as an engineering specification that you can hand directly to Codex. It defines the architecture, technology stack, functional requirements, database schemas, API contracts, algorithms, security model, dashboard requirements, development phases and acceptance criteria.

The objective is not to build another screen-time application. It is to build a **programmable data infrastructure for your life**, where every supported digital activity becomes a structured, queryable event that can contribute to understanding your behavior.

The initial implementation will target your Windows 11 desktop, Samsung Galaxy A36, Firefox browser and existing Ollama and Tailscale infrastructure. Your hardware is sufficient to self-host the proposed system without purchasing additional equipment.

## **1. Product requirements document (PRD)**

### **1.1 Primary objectives**

LifeAPI must:

- Automatically collect digital activity across Windows and Android.
- Track application usage, active time, idle time, browsing behavior and application switching.
- Detect potentially unintentional scrolling and repetitive consumption patterns.
- Maintain a unified chronological timeline of activities.
- Continue collecting data without internet connectivity.
- Recover activity records after unexpected termination or device shutdown.
- Analyze how activities align with personal goals.
- Generate daily, weekly, monthly and annual behavioral reports.
- Provide a documented REST API for external integrations.
- Support natural-language queries about historical activity.
- Operate without requiring paid services.

### **1.2 Design principles**

| Principle        | Implementation                                                |
| ---------------- | ------------------------------------------------------------- |
| Local-first      | Persist data on the originating device before synchronization |
| Offline-first    | Tracking continues when the central server is unavailable     |
| Privacy-first    | Personal information remains under user control               |
| Crash-resistant  | Incremental persistence instead of shutdown-only logging      |
| Modular          | Independently replaceable collectors and analytics modules    |
| Extensible       | New data sources can be added without redesigning the backend |
| Explainable AI   | Every behavioral conclusion has supporting evidence           |
| Low overhead     | Minimal CPU, RAM, battery and network consumption             |
| User sovereignty | Export, modify and permanently delete collected information   |
| Context-aware    | Distinguish intentional recreation from unplanned distraction |

### **1.3 Scope boundaries**

The system must distinguish three levels of information:

| Level          | Example                                          | Reliability       |
| -------------- | ------------------------------------------------ | ----------------- |
| Observed       | Instagram was active for 45 minutes              | High              |
| Inferred       | The session exhibited passive scrolling patterns | Variable          |
| User-confirmed | I opened Instagram because I was bored           | Confirmed by user |

The system must never present inferred motivations as established facts.

Physical activities away from devices, emotional states, internal thoughts and exact intentions cannot be reliably collected automatically. These require optional integrations or user input.

## **2. Complete system architecture**

### **2.1 Architectural pattern**

Use a **modular monolith with distributed collection agents and event-driven ingestion**.

Do not start with microservices, Kubernetes, Kafka or multiple independently deployed backend services. They introduce unnecessary operational complexity for a single-user system.

The collectors operate independently, while the backend remains a modular application with clearly defined internal interfaces.

### **2.2 Data flow**

1

User performs an activity

2

Device collector observes supported metadata

3

Event is validated and persisted locally

4

Synchronization worker uploads pending events

5

Backend validates and deduplicates events

6

Database stores canonical activity records

7

Analytics engine reconstructs activity sessions

8

Intelligence engine generates behavioral insights

9

Dashboard displays updated results

## **3. Final technology stack**

The following technologies should be treated as the initial engineering decisions unless a documented compatibility issue requires modification.

| Layer                   | Technology                 |
| ----------------------- | -------------------------- |
| Desktop collector       | Python 3.12                |
| Windows integration     | Win32 API, PyWin32, ctypes |
| Process monitoring      | psutil                     |
| Windows tray interface  | pystray                    |
| Desktop packaging       | PyInstaller                |
| Android frontend        | React Native + TypeScript  |
| Android native modules  | Kotlin                     |
| Android persistence     | Room / SQLite              |
| Android background work | WorkManager                |
| Browser collector       | Firefox WebExtensions      |
| Backend                 | FastAPI                    |
| Data validation         | Pydantic v2                |
| ORM                     | SQLAlchemy 2               |
| Database migrations     | Alembic                    |
| Central database        | PostgreSQL                 |
| Desktop persistence     | SQLite with WAL            |
| Frontend framework      | Next.js + TypeScript       |
| UI components           | shadcn/ui                  |
| Styling                 | Tailwind CSS               |
| Charts                  | Recharts                   |
| Frontend state          | Zustand                    |
| Server-state management | TanStack Query             |
| Analytics               | Pandas, NumPy              |
| Advanced ML             | scikit-learn               |
| AI inference            | Ollama                     |
| API documentation       | OpenAPI / Swagger          |
| Networking              | Tailscale + HTTPS          |
| Reverse proxy           | Caddy                      |
| Infrastructure          | Docker Compose             |
| Backend testing         | pytest                     |
| Frontend testing        | Vitest + Playwright        |
| Android testing         | JUnit                      |
| Version control         | Git                        |
| CI/CD                   | GitHub Actions             |
| Logging                 | Structured JSON logs       |

### **Technologies to avoid initially**

Redis, Kafka, Kubernetes, Elasticsearch, paid AI APIs, cloud-dependent authentication, vector databases and complex autonomous AI frameworks are not necessary for the MVP.

PostgreSQL, SQLite and a deterministic analytics engine are sufficient to support the initial system.

## **4. Repository architecture**

Codex should create a monorepo with independently maintainable applications.

&#x20;**lifeapi/**

apps/

User-facing applications

dashboard/ — Next.js web dashboard

mobile/ — React Native Android app

desktop-tray/ — Windows control interface

agents/

Telemetry collection

windows/ — Windows collector

firefox/ — Browser extension

services/

Backend and processing

api/ — FastAPI backend

analytics/ — Behavioral analytics

intelligence/ — Ollama integration

worker/ — Scheduled processing

packages/

Shared contracts and configuration

schemas/ — Canonical event schemas

api-client/ — Generated TypeScript client

config/ — Shared settings

infrastructure/

Deployment and operations

docker/

caddy/

scripts/

backups/

tests/

Cross-component validation

integration/

end-to-end/

fixtures/

performance/

docs/

Engineering documentation

architecture/

api/

privacy/

decisions/

roadmap/

AGENTS.md

README.md

BLUEPRINT.md

docker-compose.yml

.env.example

.gitignore

Makefile

`AGENTS.md` is particularly important because it will define persistent development instructions for Codex throughout the project.

## **5. Windows telemetry agent**

**Internal service name:** `lifeapi-windows-agent`

The Windows agent is responsible for automatically collecting activity from the desktop environment without requiring manual interaction.

### **5.1 Collection modules**

| Module               | Responsibility                            | Collection strategy                     |
| -------------------- | ----------------------------------------- | --------------------------------------- |
| Foreground collector | Active application                        | Poll every 1–2 seconds                  |
| Window collector     | Active window metadata                    | On foreground change                    |
| Process collector    | Selected process lifecycle events         | Event-driven or periodic reconciliation |
| Idle collector       | Time since last user interaction          | Every 2 seconds                         |
| Power collector      | Sleep, wake, shutdown                     | Windows system events                   |
| Session collector    | Login, logout, lock, unlock               | Windows session events                  |
| Display collector    | Display and session state where available | Event-driven                            |
| Resource collector   | CPU, RAM and GPU utilization              | Optional, every 60 seconds              |
| Network collector    | Network consumption totals                | Optional, every 60 seconds              |
| Gaming collector     | Active gaming sessions                    | Foreground process classification       |
| Persistence manager  | Durable local storage                     | Every 5 seconds                         |
| Sync manager         | Upload unsynchronized events              | Every 30–60 seconds                     |
| Recovery manager     | Recover incomplete sessions               | On startup                              |

### **5.2 Windows native APIs**

| API                                | Purpose                                 |
| ---------------------------------- | --------------------------------------- |
| `GetForegroundWindow()`            | Identify foreground window              |
| `GetWindowText()`                  | Retrieve permitted window metadata      |
| `GetWindowThreadProcessId()`       | Resolve process identifier              |
| `GetLastInputInfo()`               | Detect user inactivity                  |
| `SetWinEventHook()`                | Observe supported window changes        |
| `WTSRegisterSessionNotification()` | Receive session lock/unlock events      |
| `WM_POWERBROADCAST`                | Handle power-state changes              |
| `WM_QUERYENDSESSION`               | Detect impending session termination    |
| `psutil.Process()`                 | Resolve executable and process metadata |

The agent must run within the interactive Windows user session. A conventional Windows service running in Session 0 cannot directly observe the user's foreground windows reliably.

### **5.3 Activity state machine**

Dashed transitions represent a return to active tracking. Application switching finalizes the previous session and starts a new one.

### **5.4 Session lifecycle requirements**

When the user changes applications, the agent must finalize the previous activity segment, calculate its duration, persist it locally and initialize the next segment.

If the foreground application remains unchanged, the agent periodically checkpoints the current session rather than creating a new database row every second.

The default inactivity threshold should be 120 seconds, configurable by application. Media playback, reading and other low-input activities require special treatment because absence of keyboard input does not necessarily indicate inactivity.

### **5.5 Desktop control interface**

The Windows application should appear in the system tray with:

- Start, pause and resume tracking.
- Pause for 15 minutes, 30 minutes or one hour.
- Private session mode.
- Today's tracked duration.
- Last successful synchronization.
- Pending event count.
- Open dashboard.
- Launch automatically with Windows.
- Excluded applications.
- Diagnostics and error logs.
- Exit application.

The application should not require administrator privileges for its normal tracking functionality.

### **5.6 Performance targets**

| Metric                            | Target                           |
| --------------------------------- | -------------------------------- |
| Average CPU utilization           | Below 1% on target desktop       |
| Typical agent RAM                 | Below 100 MB                     |
| Foreground detection latency      | Under 2 seconds                  |
| Crash-related activity loss       | Target maximum 5–10 seconds      |
| Idle-state accuracy               | Within polling interval          |
| Network usage                     | Batched, metadata-only transfers |
| Tracking during offline operation | Supported                        |
| Gaming interference               | No perceptible impact            |

These are engineering targets, not guaranteed performance figures. Codex must implement benchmarks to verify them.

The agent must avoid DLL injection, game-memory inspection, keyboard logging and anti-cheat-sensitive techniques.

## **6. Android telemetry agent**

**Internal application name:** `lifeapi-mobile`

**Development approach:** React Native with native Kotlin modules.

React Native handles the interface, while native Android code handles telemetry collection, permissions, durable storage and background synchronization.

JavaScript timers must not be used as the primary background tracking mechanism.

### **6.1 Native collection modules**

| Module                     | Android implementation                 |
| -------------------------- | -------------------------------------- |
| Application usage          | `UsageStatsManager`                    |
| Foreground transitions     | `UsageEvents`                          |
| Screen state               | Usage events and supported broadcasts  |
| Device lock/unlock         | Keyguard and usage events              |
| Scroll detection           | Optional `AccessibilityService`        |
| Notification statistics    | Optional `NotificationListenerService` |
| Background synchronization | `WorkManager`                          |
| Continuous operation       | Foreground service where permitted     |
| Local persistence          | Room                                   |
| Device restart recovery    | Boot receiver and scheduled work       |
| Secure credentials         | Android Keystore                       |
| Physical activity          | Optional Health Connect integration    |

### **6.2 Android permissions**

| Permission or access           | Requirement | Purpose                            |
| ------------------------------ | ----------- | ---------------------------------- |
| Internet                       | Required    | Synchronization                    |
| Usage access                   | Required    | Application activity history       |
| Notifications                  | Conditional | Tracking status and interventions  |
| Accessibility access           | Optional    | Supported scrolling signals        |
| Notification access            | Optional    | Notification counts                |
| Boot completed                 | Conditional | Restore eligible background work   |
| Battery optimization exemption | Optional    | Improve background reliability     |
| Health Connect access          | Future      | Activity and wellness integrations |

Every permission must have an onboarding explanation describing exactly what is collected.

Denying optional permissions must not prevent basic application usage tracking.

### **6.3 Android background architecture**

**React Native interface**

Dashboard, permissions, goals, settings

**Kotlin native integration**

UsageStats, optional accessibility events, system state

**Room database**

Activity events, checkpoints, synchronization queue

**WorkManager synchronization**

Network constraints, retry policy, periodic reconciliation

**LifeAPI backend**

### **6.4 Doomscrolling telemetry**

When accessibility access is explicitly enabled, the collector may capture supported metadata such as:

- Scroll event count.
- Scroll direction where available.
- Time between scroll events.
- Continuous scrolling duration.
- Application package identifier.
- Frequency of returning to the same application.
- Session duration.
- Screen interaction frequency.
- Time of day.

It must not capture private messages, typed text, accessibility node text, passwords, screenshots or full screen contents.

Some applications use custom-rendered interfaces that do not reliably expose scrolling events. In these cases, the analytics engine must reduce its confidence or fall back to application usage patterns.

### **6.5 Android-specific reliability requirements**

Samsung's background process management and Android's execution restrictions can interrupt continuous tracking.

The application must implement periodic usage-history reconciliation, persistent queues, permission-health checks and tracking-gap detection.

If Android kills the collector, the application should recover available usage events when execution resumes. It must mark unavailable scrolling telemetry as missing rather than inventing it.

A force-stopped Android application cannot guarantee automatic recovery until the operating system permits execution again, typically after the user relaunches it.

### **6.6 Mobile application screens**

| Screen        | Function                                     |
| ------------- | -------------------------------------------- |
| Onboarding    | Explain tracking and configure permissions   |
| Home          | Today's activity and behavioral insights     |
| Timeline      | Chronological activity history               |
| Applications  | Per-application usage                        |
| Doomscrolling | Passive consumption analytics                |
| Goals         | Define and manage personal objectives        |
| Focus         | Start intentional focus sessions             |
| AI assistant  | Query historical data                        |
| Devices       | View connected collectors                    |
| Privacy       | Exclusions, retention, data deletion         |
| Settings      | Server configuration and thresholds          |
| Diagnostics   | Permission status, queue and tracking health |

## **7. Firefox browser extension**

**Internal name:** `lifeapi-browser-agent`

Application-level tracking cannot distinguish between studying on Firefox and spending two hours on social media. A dedicated browser extension solves this problem.

### **7.1 Browser telemetry**

| Data                  | Default behavior           |
| --------------------- | -------------------------- |
| Active tab domain     | Collected                  |
| Tab activation time   | Collected                  |
| Navigation timestamps | Collected                  |
| Browser focus state   | Collected                  |
| Active tab duration   | Collected                  |
| Page title            | Disabled by default        |
| Full URL              | Disabled by default        |
| URL query parameters  | Never collected by default |
| Private browsing      | Excluded                   |
| Form contents         | Never collected            |
| Passwords             | Never collected            |
| Page contents         | Never collected            |

### **7.2 WebExtension interfaces**

Use supported interfaces including `tabs.onActivated`, `tabs.onUpdated`, `windows.onFocusChanged`, `idle.onStateChanged`, `storage.local` and, where appropriate, `webNavigation`.

The extension must only attribute active browsing time when the browser is focused and the relevant tab is active.

### **7.3 Browser-to-desktop correlation**

The browser extension must enrich the desktop activity rather than duplicate it.

For example, a 30-minute Firefox session containing 20 minutes of GitHub and 10 minutes of YouTube represents 30 minutes of desktop activity, not 60 minutes.

Browser activity becomes a child segment of the corresponding desktop session.

## **8. Unified event architecture**

All collectors must produce events conforming to a shared, versioned schema.

### **8.1 Canonical event fields**

| Field             | Type              | Description                          |
| ----------------- | ----------------- | ------------------------------------ |
| `event_id`        | UUID              | Globally unique event identifier     |
| `schema_version`  | Integer           | Event format version                 |
| `user_id`         | UUID              | Data owner                           |
| `device_id`       | UUID              | Originating device                   |
| `collector_id`    | String            | Collector identifier                 |
| `platform`        | Enum              | Windows, Android, browser            |
| `event_type`      | Enum              | Type of activity                     |
| `occurred_at`     | UTC timestamp     | Event occurrence                     |
| `received_at`     | UTC timestamp     | Server ingestion time                |
| `session_id`      | UUID, nullable    | Associated session                   |
| `sequence_number` | Integer           | Collector-local event ordering       |
| `application_id`  | String, nullable  | Canonical application identity       |
| `duration_ms`     | Integer, nullable | Measured duration                    |
| `timezone`        | String            | Original device timezone             |
| `metadata`        | JSON object       | Event-specific metadata              |
| `quality_flags`   | Array             | Missing, estimated or recovered data |
| `source_version`  | String            | Collector software version           |

### **8.2 Supported event types**

| Event type                  | Meaning                            |
| --------------------------- | ---------------------------------- |
| `app.foreground.started`    | Application becomes active         |
| `app.foreground.ended`      | Application loses foreground       |
| `app.session.checkpoint`    | Incremental activity persistence   |
| `app.session.completed`     | Completed activity segment         |
| `device.idle.started`       | Device becomes inactive            |
| `device.idle.ended`         | User activity resumes              |
| `device.locked`             | Device locks                       |
| `device.unlocked`           | Device unlocks                     |
| `device.sleep`              | Device enters sleep                |
| `device.wake`               | Device resumes                     |
| `device.shutdown`           | Shutdown observed                  |
| `device.boot`               | Startup observed                   |
| `screen.on`                 | Screen becomes active              |
| `screen.off`                | Screen becomes inactive            |
| `browser.tab.activated`     | Browser tab becomes active         |
| `browser.navigation`        | Active website changes             |
| `browser.session.completed` | Browsing segment ends              |
| `scroll.batch`              | Aggregated scrolling metadata      |
| `notification.batch`        | Aggregated notification counts     |
| `focus.started`             | Intentional focus session begins   |
| `focus.ended`               | Intentional focus session ends     |
| `intent.recorded`           | User declares activity intention   |
| `collector.heartbeat`       | Collector health update            |
| `collector.gap.detected`    | Missing tracking interval detected |

### **8.3 Event ingestion guarantees**

The system must use **at-least-once delivery with idempotent ingestion**.

An event may be uploaded more than once because of network failure or lost acknowledgments. The backend must use its unique event identifier to ensure that it is only stored once.

Additional requirements include out-of-order event handling, clock-drift detection, schema validation, transaction-based batch ingestion, configurable payload limits and explicit acknowledgment of successfully persisted events.

## **9. Database architecture**

Use PostgreSQL as the central source of truth and SQLite-based persistence on individual collectors.

### **9.1 Entity relationship diagram**

Simplified logical data model. Full foreign keys and constraints are defined during schema implementation.

### **9.2 Required database tables**

| Table                     | Responsibility                            |
| ------------------------- | ----------------------------------------- |
| `users`                   | User identity and preferences             |
| `devices`                 | Registered devices                        |
| `device_credentials`      | Hashed device authentication tokens       |
| `collectors`              | Collector identity and version            |
| `applications`            | Canonical application registry            |
| `application_aliases`     | Platform-specific application identifiers |
| `raw_events`              | Immutable observed telemetry              |
| `activity_sessions`       | Reconstructed activity intervals          |
| `browser_sessions`        | Domain-level browsing segments            |
| `scroll_metrics`          | Aggregated scrolling statistics           |
| `notification_metrics`    | Notification frequency                    |
| `device_state_intervals`  | Idle, locked, sleeping states             |
| `activity_categories`     | Classification taxonomy                   |
| `classification_rules`    | User-defined classification logic         |
| `session_classifications` | Derived labels and confidence             |
| `daily_metrics`           | Daily aggregations                        |
| `hourly_metrics`          | Hourly aggregations                       |
| `goals`                   | Personal objectives                       |
| `goal_schedules`          | Intended activity schedules               |
| `goal_progress`           | Measured goal completion                  |
| `intent_records`          | User-declared intentions                  |
| `focus_sessions`          | Intentional work intervals                |
| `behavioral_patterns`     | Recurring behavioral findings             |
| `ai_insights`             | Generated insights                        |
| `insight_evidence`        | Supporting metric references              |
| `user_feedback`           | Corrections and confirmations             |
| `interventions`           | Behavioral notifications                  |
| `sync_batches`            | Ingestion acknowledgments                 |
| `collector_health`        | Device and collector status               |
| `processing_jobs`         | Durable analytics jobs                    |
| `audit_logs`              | Security-sensitive system operations      |
| `privacy_settings`        | Collection and retention preferences      |
| `tracking_exclusions`     | Excluded applications and domains         |

### **9.3 Activity session schema**

The `activity_sessions` table is the primary analytical entity.

| Column                      | Type           |
| --------------------------- | -------------- |
| `id`                        | UUID           |
| `user_id`                   | UUID           |
| `device_id`                 | UUID           |
| `application_id`            | UUID           |
| `parent_session_id`         | UUID, nullable |
| `started_at`                | TIMESTAMPTZ    |
| `ended_at`                  | TIMESTAMPTZ    |
| `duration_ms`               | BIGINT         |
| `active_duration_ms`        | BIGINT         |
| `idle_duration_ms`          | BIGINT         |
| `category_id`               | UUID, nullable |
| `classification_confidence` | REAL           |
| `is_recovered`              | BOOLEAN        |
| `is_estimated`              | BOOLEAN        |
| `quality_flags`             | JSONB          |
| `metadata`                  | JSONB          |
| `created_at`                | TIMESTAMPTZ    |
| `updated_at`                | TIMESTAMPTZ    |

All durations must use consistent integer units. All timestamps must be stored in UTC and converted to the user's configured timezone for reporting.

### **9.4 Database indexing**

Create indexes for:

- User and event timestamp.
- Device and event timestamp.
- User and session start time.
- Application and session start time.
- Event identifier uniqueness.
- Collector sequence number.
- Pending processing jobs.
- User and daily metric date.

Use PostgreSQL JSONB indexes only for metadata fields that are actually queried. Avoid premature indexing and partitioning until profiling demonstrates the need.

## **10. Backend API specification**

**Base path:** `/api/v1`

**Protocol:** HTTPS\
**Data format:** JSON\
**Authentication:** Device tokens and authenticated user sessions\
**Documentation:** Automatically generated OpenAPI specification

### **10.1 Authentication and devices**

| Method | Endpoint                     | Function               |
| ------ | ---------------------------- | ---------------------- |
| POST   | `/auth/login`                | Authenticate user      |
| POST   | `/auth/logout`               | Terminate session      |
| POST   | `/auth/refresh`              | Refresh access token   |
| POST   | `/devices/pair`              | Register device        |
| GET    | `/devices`                   | List connected devices |
| GET    | `/devices/{id}`              | Device information     |
| POST   | `/devices/{id}/rotate-token` | Rotate credential      |
| DELETE | `/devices/{id}`              | Revoke device access   |

### **10.2 Telemetry ingestion**

| Method | Endpoint                | Function                   |
| ------ | ----------------------- | -------------------------- |
| POST   | `/events/batch`         | Upload event batch         |
| GET    | `/events`               | Query permitted raw events |
| POST   | `/collectors/heartbeat` | Update collector status    |
| GET    | `/collectors/status`    | Collection health          |
| GET    | `/sync/status`          | Synchronization status     |

### **10.3 Activity and analytics**

| Method | Endpoint                      | Function                  |
| ------ | ----------------------------- | ------------------------- |
| GET    | `/activity/today`             | Today's activity summary  |
| GET    | `/activity/timeline`          | Unified timeline          |
| GET    | `/activity/sessions`          | Activity session records  |
| GET    | `/activity/applications`      | Application usage         |
| GET    | `/activity/websites`          | Website usage             |
| GET    | `/activity/hourly`            | Hourly distribution       |
| GET    | `/analytics/productivity`     | Goal-aligned productivity |
| GET    | `/analytics/doomscrolling`    | Scrolling analysis        |
| GET    | `/analytics/distractions`     | Interruption analysis     |
| GET    | `/analytics/focus`            | Focus metrics             |
| GET    | `/analytics/opportunity-cost` | Reclaimable time          |
| GET    | `/analytics/patterns`         | Behavioral patterns       |
| GET    | `/analytics/compare`          | Compare date ranges       |
| GET    | `/analytics/coverage`         | Tracking completeness     |

### **10.4 Goals and intentional activity**

| Method | Endpoint               | Function            |
| ------ | ---------------------- | ------------------- |
| GET    | `/goals`               | List goals          |
| POST   | `/goals`               | Create goal         |
| PATCH  | `/goals/{id}`          | Modify goal         |
| DELETE | `/goals/{id}`          | Remove goal         |
| GET    | `/goals/{id}/progress` | Goal completion     |
| POST   | `/intent`              | Declare intention   |
| POST   | `/focus/start`         | Begin focus session |
| POST   | `/focus/stop`          | End focus session   |
| GET    | `/focus/history`       | Focus history       |

### **10.5 Artificial intelligence**

| Method | Endpoint              | Function                  |
| ------ | --------------------- | ------------------------- |
| POST   | `/ai/ask`             | Natural-language query    |
| GET    | `/ai/insights`        | Historical insights       |
| POST   | `/ai/report/generate` | Generate report           |
| GET    | `/ai/report/{id}`     | Retrieve generated report |
| POST   | `/ai/feedback`        | Correct AI interpretation |
| GET    | `/ai/status`          | Model availability        |

### **10.6 Privacy and administration**

| Method | Endpoint                   | Function                         |
| ------ | -------------------------- | -------------------------------- |
| GET    | `/privacy/settings`        | Collection preferences           |
| PATCH  | `/privacy/settings`        | Modify preferences               |
| POST   | `/privacy/exclusions`      | Add exclusion                    |
| DELETE | `/privacy/exclusions/{id}` | Remove exclusion                 |
| POST   | `/privacy/export`          | Export personal data             |
| POST   | `/privacy/delete-range`    | Delete selected records          |
| POST   | `/privacy/purge`           | Permanently delete all user data |
| GET    | `/health/live`             | Service liveness                 |
| GET    | `/health/ready`            | Service readiness                |
| GET    | `/system/status`           | Infrastructure status            |

### **10.7 API contract requirements**

Every endpoint must have a typed request and response schema, authentication requirements, documented error responses and automated tests.

List endpoints must support appropriate date filters, device filters, pagination and deterministic ordering.

Destructive operations must require explicit confirmation and stronger authentication where appropriate.

## **11. Synchronization and crash recovery**

This is one of the most critical engineering components.

### **11.1 Synchronization lifecycle**

**PENDING**

Event committed to local storage

**IN_FLIGHT**

Event included in upload batch

**SERVER_COMMITTED**

Backend transaction completed

**ACKNOWLEDGED**

Collector receives successful acknowledgment

**RETAINED / PURGED**

Local retention policy determines cleanup

### **11.2 Synchronization policy**

| Parameter                    | Initial value                            |
| ---------------------------- | ---------------------------------------- |
| Desktop sync interval        | 30 seconds                               |
| Android sync                 | Opportunistic and scheduled              |
| Maximum batch size           | 500 events                               |
| Maximum request payload      | 1 MB                                     |
| Request timeout              | 15 seconds                               |
| Initial retry delay          | 5 seconds                                |
| Maximum retry delay          | 15 minutes                               |
| Retry strategy               | Exponential backoff with jitter          |
| Acknowledged local retention | 7 days                                   |
| Unsynchronized retention     | Until synchronized or explicitly deleted |

Android periodic WorkManager tasks are not exact timers. They are subject to minimum scheduling intervals and operating-system restrictions.

### **11.3 Failure scenarios**

| Failure                         | Required behavior                           |
| ------------------------------- | ------------------------------------------- |
| Internet disconnected           | Continue collecting locally                 |
| Backend offline                 | Queue events and retry                      |
| PC unexpectedly shuts down      | Recover last persisted checkpoint           |
| Android process killed          | Reconcile available usage history           |
| Duplicate batch received        | Deduplicate by event identifier             |
| Server crashes during ingestion | Roll back incomplete transaction            |
| Acknowledgment lost             | Resend safely                               |
| Incorrect device clock          | Flag timestamp uncertainty                  |
| Storage capacity exhausted      | Warn user and stop safely                   |
| Token revoked                   | Stop synchronization and request re-pairing |
| Corrupted local database        | Preserve recoverable data and report error  |

### **11.4 Hosting availability**

Your desktop will initially host the central backend.

When the PC is switched off, the phone continues collecting locally. The central dashboard and AI engine will be unavailable until the server comes back online, although the mobile app can still display locally calculated metrics.

This is an intentional trade-off to avoid recurring hosting costs. Continuous remote dashboard availability would require an always-on server or another hosting environment.

## **12. Behavioral analytics engine**

The analytics engine must remain independent of the LLM. Every numerical metric must be calculated programmatically.

### **12.1 Activity classification taxonomy**

| Category                | Examples                                         |
| ----------------------- | ------------------------------------------------ |
| Deep work               | Coding, project development                      |
| Learning                | Courses, educational videos, language practice   |
| Administrative          | Email, applications, document management         |
| Communication           | Messaging, calls                                 |
| Creative                | Design, writing, editing                         |
| Intentional recreation  | Gaming, films, planned entertainment             |
| Passive consumption     | Unplanned feed browsing                          |
| Potential doomscrolling | Prolonged, repetitive, unintentional consumption |
| Personal maintenance    | Health, finances, planning                       |
| Neutral                 | Settings, file management                        |
| Idle                    | No detected interaction                          |
| Unknown                 | Insufficient classification evidence             |

Application identity alone must not determine productivity.

For example, YouTube may represent education or entertainment. Discord may represent collaboration or distraction. Gaming may represent planned recreation rather than wasted time.

### **12.2 Classification priority**

Apply classification sources in the following order:

1. Explicit user correction.
2. User-declared activity intention.
3. Application-specific and domain-specific rules.
4. Scheduled goal context.
5. Behavioral evidence.
6. Historical user-confirmed patterns.
7. Optional AI-assisted classification.
8. Unknown classification.

Every classification must store its source, confidence and algorithm version.

### **12.3 Core analytics metrics**

| Metric                     | Definition                                              |
| -------------------------- | ------------------------------------------------------- |
| Device active time         | Active intervals for an individual device               |
| Unique digital time        | Union of active intervals across devices                |
| Goal-aligned time          | Time attributed to declared objectives                  |
| Intentional recreation     | Planned leisure activity                                |
| Unplanned consumption      | Estimated unintentional media usage                     |
| Context switches           | Number of meaningful activity transitions               |
| Focus duration             | Sustained goal-aligned activity intervals               |
| Focus recovery time        | Time required to resume an interrupted task             |
| Notification interruptions | App transitions associated with notifications           |
| App reopening frequency    | Repeated visits to the same application                 |
| Tracking coverage          | Fraction of relevant intervals with available telemetry |
| Estimated reclaimable time | User-confirmed or high-confidence avoidable usage       |

## **13. Doomscrolling detection engine**

This should be the flagship analytical feature.

**Internal module:** `doomscroll_engine`

### **13.1 Detection philosophy**

Doomscrolling is not equivalent to using Instagram, YouTube or Reddit.

The engine should identify potentially unintentional, repetitive consumption patterns using multiple independent signals. The initial implementation is a heuristic detector, not a clinically validated assessment of compulsive behavior.

### **13.2 Input features**

| Feature                              | Maximum contribution |
| ------------------------------------ | -------------------- |
| Prolonged uninterrupted consumption  | 25                   |
| Repetitive scrolling or navigation   | 25                   |
| Frequent reopening of the same app   | 15                   |
| Interruption of planned activity     | 15                   |
| Exceeding declared session intention | 10                   |
| Repeated rapid content transitions   | 10                   |
| **Total**                            | **100**              |

These initial weights are engineering assumptions. They must be configurable and calibrated using user feedback.

### **13.3 Risk scoring model**

### **Interactive doomscrolling detector prototype**

Adjust the observed behavioral signals. Disable a signal to simulate missing telemetry.

Estimated risk score

# **78/100**

High-risk consumption pattern

Prolonged consumption

80%

Repetitive scrolling

90%

Repeated app reopening

60%

Interrupting planned work

70%

Exceeded intended duration

100%

Rapid content transitions

60%

Weighted evidence coverage

**100%**

Illustrative scoring model. The result is a behavioral estimate, not a diagnosis or proof of intent.

### **13.4 Detection pipeline**

The detector should segment social media sessions, aggregate available scroll events, calculate feature values, evaluate declared intentions, apply the scoring model and generate an evidence-backed classification.

Initial thresholds:

| Score                 | Classification                  |
| --------------------- | ------------------------------- |
| 0–24                  | Low-risk                        |
| 25–44                 | Passive consumption             |
| 45–69                 | Potential doomscrolling         |
| 70–100                | High-risk doomscrolling pattern |
| Insufficient evidence | Unknown                         |

The score and evidence coverage must remain separate. A high score calculated from limited telemetry should not automatically become a high-confidence finding.

### **13.5 Intervention system**

The application can optionally intervene during a prolonged session.

| Trigger                              | Example intervention                     |
| ------------------------------------ | ---------------------------------------- |
| 15 minutes of continuous consumption | Display elapsed time                     |
| 30 minutes beyond declared intention | Ask whether to continue                  |
| Repeated reopening                   | Suggest a short focus session            |
| Interruption of scheduled learning   | Remind user of the selected goal         |
| End of extended session              | Ask whether the activity was intentional |

Interventions must be opt-in, rate-limited and dismissible. They must not block applications by default or use shaming language.

## **14. Productivity and attention scoring**

### **14.1 Productivity score**

Avoid defining productivity simply as work time divided by screen time.

Instead, calculate a configurable score based on the user's declared objectives.

\\[ P=0.40G+0.25F+0.20I+0.15R \\]

Where:

| Component | Weight | Meaning                    |
| --------- | ------ | -------------------------- |
| G         | 40%    | Goal completion            |
| F         | 25%    | Focus consistency          |
| I         | 20%    | Intentional use of time    |
| R         | 15%    | Recovery from distractions |

Each component is normalized to a scale of 0–100.

The dashboard must show how the score was calculated. Planned rest should not reduce the score merely because it is not work.

If no goals or sufficient activity data exist, the system should display an incomplete assessment rather than assigning an arbitrary score.

### **14.2 Attention Fragmentation Index**

The Attention Fragmentation Index measures how frequently meaningful work is interrupted.

Inputs include context switches per active hour, median uninterrupted session duration, short-session frequency, interruption count and focus recovery time.

An example analytical output might be:

Attention fragmentation

# **68/100**

Context switches

# **74**

Median focus interval

# **12m 40s**

Average recovery time

# **8m 12s**

The longest uninterrupted work intervals occurred between 10 AM and 12 PM. Frequent social media transitions fragmented afternoon development sessions.

Simulated dashboard output.

Meaningful switches should exclude transient operating-system windows, authentication dialogs and short application transitions that belong to the same task.

## **15. Cross-device activity reconciliation**

This module prevents one of the most common errors in cross-platform screen-time analytics: double-counting time.

### **Overlapping activity example**

Summed device time

# **75 minutes**

Unique elapsed time

# **60 minutes**

### **15.1 Reconciliation algorithm**

Use an interval-union or sweep-line algorithm to process overlapping activity segments.

For each interval, identify active devices, parent-child browser relationships, idle states and available interaction evidence.

The system must maintain three distinct metrics:

- **Device time:** Sum of activity durations across devices.
- **Unique digital time:** Union of overlapping intervals.
- **Primary attention estimate:** Estimated device or task receiving attention.

Primary attention must remain unknown when the available evidence cannot distinguish between simultaneous activities.

## **16. Opportunity cost and goal engine**

The opportunity cost engine translates potentially reclaimable time into personally relevant alternatives.

### **16.1 Goal structure**

Each goal must contain a title, category, priority, target duration or measurable outcome, preferred schedule, associated applications or domains, deadline, progress and status.

For your initial configuration, goals could include Russian language learning, React Native development, DSA practice, cybersecurity learning and EmotiGlass development.

### **16.2 Opportunity cost calculation**

\\[ T_r=T_d\times R \\]

Where:

- \\(T_r\\) = estimated reclaimable time.
- \\(T_d\\) = detected unplanned consumption time.
- \\(R\\) = realistic reduction target between 0 and 1.

The system should not assume that every minute of recreational screen time can or should be converted into productive work.

### **Time recovery simulator**

Daily unplanned consumption

**120 minutes**

Reduction target

**50%**

Recovered daily

# **60 min**

Recovered weekly

# **7.0h**

Recovered monthly

# **30.0h**

Recovered annually

# **365h**

**Example weekly allocation**

Personal projects

2.8h

DSA and cybersecurity

1.8h

Russian learning

1.4h

Exercise or rest

1.1h

Illustrative allocation, configurable through the goals engine.

### **16.3 Intent vs. action analysis**

The system should compare planned activities with actual behavior.

For example, if a two-hour development session was scheduled but the user completed 65 minutes of development, 25 minutes of unplanned browsing and 30 minutes of other activities, the report should identify the discrepancy without assuming the reason.

The user can optionally explain what happened, allowing the system to improve its future classifications.

## **17. Artificial intelligence architecture**

**Internal service:** `lifeapi-intelligence`

Use your existing Ollama installation as the initial inference provider.

The LLM should act as an interpretation and conversational layer, not the source of numerical analytics.

### **17.1 AI processing architecture**

**User question**

Why was I less productive this week?

**Query planner**

Identify date range, required metrics and comparison period

**Allowlisted analytical tools**

Retrieve productivity, focus, interruptions, goals and coverage

**Context builder**

Validated numerical evidence, historical patterns, user preferences

**Ollama inference**

Structured interpretation and personalized recommendations

**Output validator**

Verify metric references, uncertainty and output schema

### **17.2 AI tool registry**

| Internal tool            | Function                         |
| ------------------------ | -------------------------------- |
| `get_activity_summary`   | Retrieve activity metrics        |
| `get_app_usage`          | Retrieve application usage       |
| `get_website_usage`      | Retrieve browsing breakdown      |
| `get_doomscroll_metrics` | Retrieve consumption patterns    |
| `get_focus_metrics`      | Retrieve attention metrics       |
| `get_goal_progress`      | Retrieve goal completion         |
| `compare_periods`        | Compare historical periods       |
| `get_behavior_patterns`  | Retrieve recurring patterns      |
| `get_tracking_coverage`  | Identify missing information     |
| `get_user_intentions`    | Retrieve declared intentions     |
| `get_opportunity_cost`   | Retrieve calculated alternatives |

The LLM must not receive unrestricted database access, arbitrary SQL execution, filesystem access or shell execution.

### **17.3 Model selection**

Given your RTX 5060 with approximately 8 GB VRAM and 32 GB system RAM, start with a quantized 3B–8B instruction-following model that produces reliable structured output.

Your existing larger coding models can remain available for development, but running a 30B model for routine daily summaries would introduce unnecessary resource consumption.

The model must be configurable through the environment and replaceable without modifying the analytics engine.

### **17.4 AI-generated report schema**

| Field                 | Purpose                           |
| --------------------- | --------------------------------- |
| `report_id`           | Unique report identifier          |
| `report_type`         | Daily, weekly, monthly            |
| `period_start`        | Analysis start                    |
| `period_end`          | Analysis end                      |
| `summary`             | Narrative overview                |
| `observations`        | Measured findings                 |
| `hypotheses`          | Possible interpretations          |
| `achievements`        | Goal-related accomplishments      |
| `behavioral_patterns` | Recurring patterns                |
| `recommendations`     | Actionable alternatives           |
| `evidence_refs`       | Supporting metric identifiers     |
| `data_limitations`    | Missing or incomplete information |
| `model_name`          | Model used                        |
| `prompt_version`      | Prompt configuration              |
| `generated_at`        | Generation timestamp              |

### **17.5 Report generation schedule**

| Report    | Default schedule        |
| --------- | ----------------------- |
| Daily     | 12:05 AM, previous day  |
| Weekly    | Monday morning          |
| Monthly   | First day of next month |
| Annual    | First day of next year  |
| On-demand | User request            |

Missed jobs must execute when the backend becomes available again. Report generation should be idempotent and must not generate duplicate reports for the same period unless regeneration is requested.

### **17.6 AI behavioral constraints**

The AI must distinguish observations from hypotheses, cite internal evidence, acknowledge missing data, avoid invented statistics and avoid diagnosing mental health conditions.

It must not equate personal worth with productivity or recommend sacrificing essential sleep, rest or social relationships to improve a numerical score.

If Ollama is unavailable, the dashboard and deterministic analytics must remain fully functional.

## **18. LifeOS dashboard specification**

The dashboard should have a professional, dark-mode-first interface inspired by modern analytics platforms rather than a conventional habit tracker.

### **18.1 Navigation architecture**

**Overview**

Daily performance and activity summary

**Life Timeline**

Chronological reconstruction of your day

**Applications**

Application and website analytics

**Doomscrolling**

Passive consumption and behavioral signals

**Focus & Attention**

Deep work and attention fragmentation

**Goals**

Intentions, objectives and progress

**Opportunity Cost**

Potentially reclaimable time

**Life Replay**

Historical activity exploration

**AI Assistant**

Natural-language life intelligence

**Reports**

Daily, weekly and monthly audits

**Devices**

Collector and synchronization status

**Settings**

Privacy, preferences and configuration

### **18.2 Overview page concept**

# **LifeOS**

Your life, quantified.

**Daily overview**

Dec 14, 2026

Digital activity

# **9h 42m**

Across 2 devices

Goal-aligned time

# **4h 18m**

72% of daily target

Doomscrolling

# **1h 42m**

Potentially unintentional

Life score

# **76/100**

Goal-based assessment

**Weekly activity trends**

Goal-aligned

Unplanned consumption

0h2h4h6h8hMonTueWedThuFriSatSun

**Today's life timeline**

Work

Recreation

Consumption

Other

&#x20;**AI daily insight**

Your longest focus interval occurred before noon. Evening consumption displaced part of your planned learning session. Consider reclaiming 45 minutes tomorrow for your development goals.

**Device status**

**Windows desktop**Last synchronized 12 seconds ago

Online

**Galaxy A36**Last synchronized 2 minutes ago

Online

Illustrative interface using simulated data.

### **18.3 Global dashboard requirements**

Every analytical page must support relevant date ranges, device filters, category filters, historical comparisons, drill-down navigation and data export.

The dashboard must include loading states, empty states, offline states, error recovery, tracking coverage indicators and clear distinctions between measured and estimated data.

The desktop dashboard should support responsive layouts for your primary and secondary monitors, while the mobile interface should prioritize concise summaries and touch-friendly controls.

### **18.4 Life Replay**

Life Replay is a historical reconstruction feature that lets you navigate through your day using an interactive timeline.

Selecting an activity should reveal the application, device, duration, classification, associated goal, available behavioral signals and classification evidence.

Users must be able to correct classifications directly from the timeline.

### **18.5 AI conversational interface**

Example supported queries:

- How much time have I spent coding this month?
- Which applications interrupt my work most frequently?
- How many hours did I spend doomscrolling last week?
- When am I generally most focused?
- What could I realistically have achieved with my unplanned consumption time?
- Compare this month with last month.
- How much time have I invested in EmotiGlass?
- Which behavioral patterns changed over the last 30 days?

Answers must link back to the relevant dashboard metrics or activity records.

## **19. Security architecture**

Because LifeAPI contains longitudinal personal behavior data, its security requirements should be treated as seriously as those of a personal financial application.

### **19.1 Threat model**

| Threat                     | Mitigation                                         |
| -------------------------- | -------------------------------------------------- |
| Unauthorized API access    | Authentication, scoped tokens, rate limiting       |
| Stolen device credential   | Token revocation and rotation                      |
| Network interception       | HTTPS and private Tailscale networking             |
| Database exposure          | Private database networking and encrypted storage  |
| Malicious event injection  | Schema validation and device authorization         |
| Replay or duplicate events | Idempotent event identifiers                       |
| SQL injection              | Parameterized ORM queries                          |
| Cross-site scripting       | Output escaping and content security policy        |
| CSRF                       | Appropriate session protections                    |
| AI prompt injection        | Untrusted metadata isolation and allowlisted tools |
| Sensitive metadata leakage | Collection minimization and redaction              |
| Accidental deletion        | Confirmation and encrypted backups                 |
| Dependency compromise      | Version locking and vulnerability scanning         |
| Collector impersonation    | Device-specific credentials                        |

### **19.2 Authentication model**

Use a single-owner account initially, while including `user_id` throughout the schema to preserve future multi-user extensibility.

User passwords should be hashed with Argon2id. Device credentials should be high-entropy random tokens stored in hashed form on the backend.

The device token should permit telemetry submission and necessary device operations, not unrestricted access to the user's entire activity history.

The web dashboard should use secure, HTTP-only session cookies or an equivalently secure session design.

### **19.3 Credential storage**

| Platform | Storage                                            |
| -------- | -------------------------------------------------- |
| Windows  | Windows Credential Manager / DPAPI                 |
| Android  | Android Keystore-backed storage                    |
| Firefox  | Extension storage with narrowly scoped credentials |
| Backend  | Protected environment or secret files              |
| Database | Hashed authentication credentials                  |

Credentials must never be committed to Git, included in screenshots, written to ordinary logs or exposed through API responses.

### **19.4 Network security**

Only authenticated HTTPS endpoints are exposed to authorized devices. PostgreSQL and Ollama must not be exposed directly to the public internet.

### **19.5 Privacy controls**

The application must provide a master tracking switch, temporary pause, application exclusions, domain exclusions, private sessions, optional collection permissions, configurable retention and permanent deletion.

Private sessions must prevent excluded data from being collected at the source, not merely hide it from the dashboard.

Sensitive applications such as password managers, authentication applications and banking applications should have conservative default collection rules.

## **20. Data retention and storage management**

### **20.1 Default retention policy**

| Data type                 | Proposed retention |
| ------------------------- | ------------------ |
| Raw activity events       | 90 days            |
| Reconstructed sessions    | 2 years            |
| Hourly aggregations       | 1 year             |
| Daily aggregations        | Indefinite         |
| AI reports                | Indefinite         |
| Scroll event batches      | 90 days            |
| Collector diagnostics     | 14 days            |
| Acknowledged local events | 7 days             |
| Encrypted backups         | 30 days            |

All retention periods must be configurable.

### **20.2 Estimated storage requirements**

### **Telemetry storage estimator**

Events collected per day

**10,000**

Average serialized event size

**600 bytes**

Daily

# **6.0 MB**

Monthly

# **180.0 MB**

90-day retention

# **540.0 MB**

Annual

# **2.19 GB**

Raw serialized payload estimate. Actual PostgreSQL storage, indexes, transaction logs and backups will add overhead.

Do not store individual mouse movements or every scroll event as independent permanent records. Aggregate high-frequency telemetry into short time windows.

### **20.3 Backup strategy**

Implement daily PostgreSQL backups, encrypted backup archives, configurable retention, backup integrity verification and a documented restoration procedure.

Deleting personal data must also invalidate derived metrics and AI reports containing that data. Backup deletion limitations and retention periods must be disclosed.

## **21. Deployment and infrastructure**

### **21.1 Docker Compose services**

| Container           | Responsibility                | Exposure           |
| ------------------- | ----------------------------- | ------------------ |
| `lifeapi-api`       | FastAPI application           | Reverse proxy only |
| `lifeapi-db`        | PostgreSQL                    | Internal network   |
| `lifeapi-dashboard` | Next.js frontend              | Reverse proxy only |
| `lifeapi-worker`    | Analytics and background jobs | Internal           |
| `lifeapi-proxy`     | Caddy HTTPS gateway           | Authorized network |
| `lifeapi-backup`    | Scheduled backups             | Internal           |

Ollama should initially remain installed directly on Windows rather than being moved into Docker. This avoids unnecessary changes to your existing GPU inference setup.

The backend must connect to Ollama through an explicitly configured host endpoint with appropriate network restrictions.

### **21.2 Environment configuration**

Codex must provide a documented `.env.example` covering:

| Variable                   | Purpose                          |
| -------------------------- | -------------------------------- |
| `DATABASE_URL`             | PostgreSQL connection            |
| `APP_ENV`                  | Development or production        |
| `APP_SECRET_KEY`           | Application cryptographic secret |
| `API_BASE_URL`             | Backend address                  |
| `PUBLIC_BASE_URL`          | Dashboard address                |
| `OLLAMA_BASE_URL`          | Local inference endpoint         |
| `OLLAMA_MODEL`             | Configured model                 |
| `DEFAULT_TIMEZONE`         | Reporting timezone               |
| `EVENT_BATCH_LIMIT`        | Maximum ingestion batch          |
| `RAW_EVENT_RETENTION_DAYS` | Raw data retention               |
| `SESSION_RETENTION_DAYS`   | Session retention                |
| `BACKUP_RETENTION_DAYS`    | Backup policy                    |
| `LOG_LEVEL`                | Logging verbosity                |
| `AI_ENABLED`               | Enable or disable inference      |

### **21.3 Windows installation deliverables**

Codex must eventually produce a packaged Windows executable, installer or installation script, startup registration, uninstall procedure and configuration interface.

Normal operation must not require opening PowerShell, manually launching Python or maintaining a terminal window.

### **21.4 Android installation deliverables**

Produce a signed release APK for personal installation, with a documented build procedure and secure signing-key handling.

The initial deployment does not require Google Play publication. Public distribution would introduce additional policy, privacy and accessibility-service compliance requirements.

### **21.5 Firefox installation deliverables**

Provide a development extension package and a documented route for persistent installation.

Firefox's normal release builds impose extension-signing requirements, so a temporary unsigned development installation must not be treated as the final deployment mechanism.

## **22. Testing and quality assurance**

Codex must implement automated tests alongside each module, not after completing the entire application.

### **22.1 Test categories**

| Category                | Coverage                                      |
| ----------------------- | --------------------------------------------- |
| Unit tests              | Scoring, duration calculation, classification |
| Schema tests            | Canonical event validation                    |
| Integration tests       | API, database and synchronization             |
| Contract tests          | Collector/backend compatibility               |
| End-to-end tests        | Activity collection to dashboard              |
| Recovery tests          | Unexpected termination                        |
| Offline tests           | Disconnected operation                        |
| Security tests          | Authentication and authorization              |
| Performance tests       | Resource usage and ingestion throughput       |
| Android lifecycle tests | Process recreation and permission changes     |
| UI tests                | Dashboard filters and navigation              |
| AI validation tests     | Evidence grounding and structured output      |

### **22.2 Mandatory acceptance scenarios**

| Test                                     | Expected result                              |
| ---------------------------------------- | -------------------------------------------- |
| Switch between two Windows applications  | Separate correctly timed sessions            |
| Leave PC inactive for five minutes       | Idle interval recorded                       |
| Lock and unlock Windows                  | Session states correctly recorded            |
| Terminate desktop collector unexpectedly | Last checkpoint recoverable                  |
| Shut down PC                             | No corruption of committed activity          |
| Use phone while backend is offline       | Local activity preserved                     |
| Reconnect phone to backend               | Pending events synchronized                  |
| Upload identical event twice             | Exactly one canonical record                 |
| Receive events out of order              | Correct reconstructed timeline               |
| Use PC and phone simultaneously          | Unique time not double-counted               |
| Browse multiple Firefox tabs             | Correct domain attribution                   |
| Open private browser window              | No private browsing telemetry                |
| Deny accessibility permission            | Basic Android tracking still works           |
| Android kills collector                  | Available usage history reconciled           |
| Missing scroll events                    | Reduced confidence or unknown classification |
| Disable Ollama                           | Deterministic dashboard still works          |
| Change timezone                          | Correct daily report boundaries              |
| Cross midnight during activity           | Duration allocated to correct days           |
| Delete selected date range               | Associated derived data invalidated          |
| Revoke device token                      | Subsequent upload rejected                   |
| Restore database backup                  | Historical records recoverable               |

### **22.3 Definition of done**

A module is complete only when its implementation, tests, documentation, error handling, security considerations and installation instructions are present and verified.

A feature that displays simulated data without a functioning data pipeline must be explicitly marked as a demonstration, not a completed feature.

## **23. Development roadmap for Codex**

Do not instruct Codex to implement the entire blueprint in one uninterrupted coding operation. That substantially increases the probability of broken integrations, incomplete features and architectural inconsistencies.

Instead, use milestone-based development with explicit acceptance gates.

### **Implementation milestones**

0/40 tasks

**M0 — Repository foundation**

1–2 days

Initialize monorepo and AGENTS.md

Configure Docker Compose and PostgreSQL

Define canonical schemas and development conventions

Create CI pipeline and test infrastructure

**M1 — Core backend**

3–5 days

Implement database models and migrations

Implement authentication and device pairing

Implement idempotent event ingestion

Generate OpenAPI documentation and API tests

**M2 — Windows collector**

4–7 days

Implement foreground and idle tracking

Implement durable local queue and checkpoints

Implement synchronization and crash recovery

Create tray interface and Windows startup integration

**M3 — Dashboard MVP**

4–7 days

Implement authenticated dashboard

Implement daily summary and timeline

Implement application breakdown and date filters

Implement device health and coverage views

**M4 — Android collector**

7–14 days

Initialize React Native and Kotlin integration

Implement UsageStats collection and Room storage

Implement WorkManager synchronization

Test Samsung background behavior and offline recovery

**M5 — Browser collector**

2–4 days

Implement Firefox active-tab tracking

Implement privacy exclusions and local queue

Implement synchronization

Correlate browser sessions with desktop sessions

**M6 — Behavioral analytics**

5–8 days

Implement session reconstruction

Implement cross-device interval reconciliation

Implement productivity and focus metrics

Implement classification rules and feedback

**M7 — Doomscrolling engine**

4–7 days

Implement optional Android scroll telemetry

Implement behavioral feature extraction

Implement scoring and confidence handling

Implement opportunity cost and interventions

**M8 — AI intelligence**

3–6 days

Integrate Ollama

Implement allowlisted analytical tools

Implement structured reports and evidence validation

Implement conversational assistant

**M9 — Production hardening**

4–7 days

Complete security and privacy testing

Implement backup and restore

Package Windows and Android applications

Complete documentation and end-to-end acceptance tests

### **Estimated project timeline**

Foundation & API

Windows agent

Dashboard

Android agent

Browser agent

Behavioral analytics

Doomscrolling

AI integration

Hardening

W1W3W5W7W9W11

| Release                         | Estimated timeline |
| ------------------------------- | ------------------ |
| Windows-only working prototype  | 1–2 weeks          |
| Cross-platform MVP              | 3–6 weeks          |
| Behavioral intelligence release | 6–9 weeks          |
| Hardened full initial release   | 8–11 weeks         |

These are planning estimates, not commitments. AI-assisted development can accelerate implementation, but Android permissions, real-device testing, packaging and integration debugging remain unavoidable.

## **24. Future expansion architecture**

The system should expose a collector interface that allows new sources to be integrated without changing the canonical event pipeline.

| Expansion                  | Capability                                 | Priority |
| -------------------------- | ------------------------------------------ | -------- |
| Calendar integration       | Planned vs. actual activities              | High     |
| Git integration            | Commits and development activity           | High     |
| VS Code extension          | Project-level coding analytics             | High     |
| Health Connect             | Steps, exercise and available sleep data   | Medium   |
| Manual journal             | Motivations and personal reflections       | Medium   |
| Location tracking          | Optional location-based activity context   | Low      |
| Gaming integrations        | Game-specific activity statistics          | Medium   |
| Financial integrations     | Spending behavior                          | Future   |
| Music integrations         | Listening activity                         | Future   |
| Smart home integration     | Environmental context                      | Future   |
| Personal knowledge graph   | Relationships between activities and goals | Future   |
| MCP server                 | External AI access to approved life data   | High     |
| Predictive behavior engine | Personalized distraction forecasts         | Future   |

### **24.1 Personal MCP server**

This would eventually turn LifeAPI into an intelligence layer accessible to compatible AI assistants.

An authenticated assistant could retrieve your activity summary, goal progress, recent behavioral patterns and available time through explicitly authorized tools.

For example, a future development assistant could identify that you have already spent four hours coding today and suggest a suitable next task based on your declared objectives.

Access must be scoped and revocable. External AI assistants must not automatically receive your entire historical dataset.

## **25. Master instructions for Codex**

The following is the implementation directive to provide to Codex alongside this blueprint. It is not application code; it establishes the engineering workflow and quality standards.

# LifeAPI — Master Engineering Directive

## Role

Act as the principal software architect, senior full-stack engineer, Windows systems developer, Android native developer, data engineer, cybersecurity engineer, AI integration engineer and QA engineer responsible for implementing LifeAPI.

The project owner will provide requirements, approve architectural decisions and perform necessary physical-device interactions. Assume the project owner will not manually write application code.

## Objective

Implement LifeAPI, a production-quality, local-first, privacy-preserving, cross-platform personal telemetry and behavioral intelligence system.

The system must collect digital activity from Windows, Android and Firefox, synchronize it with a central backend, reconstruct activity sessions, calculate behavioral metrics and provide an intelligent dashboard with personalized recommendations.

The supplied LifeAPI Technical Blueprint is the primary requirements specification.

## Engineering constraints

- Use the technology stack and architectural decisions specified in the blueprint.
- Prioritize correctness, maintainability, reliability, privacy and performance.
- Do not introduce paid services or mandatory cloud dependencies.
- Do not require root access on Android.
- Do not require administrator privileges for routine Windows tracking.
- Do not use invasive monitoring techniques.
- Do not collect passwords, keystrokes, private messages, clipboard contents or continuous screenshots.
- Do not fabricate activity data or behavioral conclusions.
- Distinguish observed facts, inferred classifications and user-confirmed information.
- Do not introduce unnecessary microservices or infrastructure.
- Keep all components modular and independently testable.

## Development workflow

Before implementing application features:

1. Inspect the existing repository and development environment.
2. Identify installed dependencies and compatibility constraints.
3. Create the repository architecture.
4. Create AGENTS.md containing persistent engineering instructions.
5. Preserve the supplied blueprint as BLUEPRINT.md.
6. Create an implementation roadmap with milestone acceptance criteria.
7. Create a requirements traceability matrix.
8. Create an architecture decision record directory.
9. Create a project status document.
10. Identify technical blockers and assumptions.

Implement the project incrementally, following milestones M0 through M9.

Do not attempt to implement the entire system in one operation.

## Milestone execution protocol

For each milestone:

1. Review the relevant blueprint requirements.
2. Identify dependencies and architectural implications.
3. Produce a concise implementation plan.
4. Implement the necessary functionality.
5. Implement unit and integration tests.
6. Execute applicable tests.
7. Fix identified failures.
8. Validate acceptance criteria.
9. Update documentation.
10. Update project status and record remaining limitations.

Do not mark a milestone complete unless its acceptance criteria are satisfied.

If a milestone requires a physical-device interaction, permission approval or installation that cannot be performed programmatically, provide the project owner with exact instructions.

## Code quality

- Use explicit types and validated interfaces.
- Follow consistent naming conventions.
- Separate business logic from infrastructure.
- Avoid duplicated logic.
- Implement structured logging.
- Implement graceful failure handling.
- Use database migrations.
- Maintain backward-compatible event schemas where practical.
- Pin dependency versions and maintain lockfiles.
- Avoid hardcoded credentials, device identifiers and machine-specific paths.
- Never suppress errors merely to make tests pass.
- Do not replace required functionality with placeholders or mock implementations without explicitly documenting them.

## Data integrity

- Persist telemetry locally before synchronization.
- Use durable queues and incremental checkpoints.
- Implement idempotent event ingestion.
- Support duplicate and out-of-order events.
- Recover incomplete sessions after unexpected termination.
- Store timestamps in UTC.
- Prevent cross-device time double-counting.
- Identify missing or unreliable telemetry.
- Maintain provenance for derived metrics and AI-generated insights.

## AI requirements

Use deterministic analytics for numerical calculations.

Use Ollama for contextual interpretation, conversational queries and personalized recommendations.

Restrict AI access to validated, allowlisted analytical interfaces.

AI outputs must include evidence references and acknowledge data limitations.

The core system must remain functional when AI inference is unavailable.

## Security requirements

Implement device-scoped authentication, secure credential storage, encrypted communication, authorization checks, privacy exclusions, data retention, backup restoration and explicit deletion workflows.

Treat browser metadata, event payloads and external content as untrusted input.

Do not expose PostgreSQL or Ollama directly to the public internet.

## Testing requirements

Test every critical data pipeline.

Include offline synchronization, duplicate ingestion, crash recovery, Android process termination, permission denial, cross-device overlap, timezone handling, privacy exclusions, authentication and backup restoration.

Never claim successful execution of tests that were not actually run.

## Required documentation

Maintain the following files throughout development:

- README.md
- AGENTS.md
- BLUEPRINT.md
- PROJECT_STATUS.md
- ROADMAP.md
- CHANGELOG.md
- SECURITY.md
- PRIVACY.md
- REQUIREMENTS_TRACEABILITY.md
- TEST_REPORT.md
- .env.example

Maintain additional documentation for architecture, database schemas, API contracts, installation, deployment, troubleshooting and architecture decisions.

## Completion requirements

The final system must provide:

- A packaged Windows tracking application.
- A functioning Android application and signed release APK.
- A Firefox browser extension.
- A documented REST API.
- A PostgreSQL database with migrations.
- A responsive web dashboard.
- Cross-device activity reconciliation.
- Doomscrolling detection and confidence scoring.
- Productivity, attention and opportunity cost analytics.
- Personal goal tracking.
- Ollama-powered reports and conversational intelligence.
- Offline synchronization and crash recovery.
- Configurable privacy and retention controls.
- Backup and restoration procedures.
- Automated tests.
- Reproducible installation instructions.

## Initial task

Begin with milestone M0 only.

Inspect the development environment, establish the repository structure, preserve the technical blueprint, define the canonical contracts, configure the foundational infrastructure and create the implementation plan.

Do not proceed to subsequent milestones until M0 has been implemented, tested and its acceptance criteria have been reviewed.

At the end of each milestone, provide a factual report containing:

- Completed functionality.
- Files created or modified.
- Tests executed and their actual results.
- Known defects and limitations.
- Architectural decisions.
- Required user actions.
- Recommended next milestone.

The objective is a genuinely functioning personal intelligence platform, not merely a visually convincing prototype.

## **26. Final project assessment**

Full-stack engineering

**9/10**

Systems programming

**9/10**

Mobile development

**9/10**

Data engineering

**9.5/10**

Artificial intelligence

**8.5/10**

Cybersecurity

**9/10**

Personal utility

**10/10**

Portfolio differentiation

**9.5/10**

Overall project complexity

# **9/10**

Recurring software cost target

# **₹0**

Implementation milestones

# **10**

Core target platforms

# **3**

### **Decisions and limitations to review before implementation**

| Decision                      | Rationale                                             |
| ----------------------------- | ----------------------------------------------------- |
| Self-hosting on your PC       | Avoid recurring hosting fees                          |
| Android-first mobile support  | Matches your existing phone                           |
| Firefox-first browser support | Matches your existing browser                         |
| Local Ollama inference        | Avoid external AI costs and data exposure             |
| Modular monolith              | Reduce infrastructure complexity                      |
| Metadata-only monitoring      | Preserve privacy without sacrificing core analytics   |
| Heuristic-first doomscrolling | Establish a measurable baseline before introducing ML |
| Single-user deployment        | Reduce authentication and operational complexity      |

The main technical uncertainty is Android background reliability and the availability of scrolling events across different applications. These must be tested on your actual phone. The proposed scoring weights, resource targets and development timelines are also provisional engineering decisions, not validated results.

No application code has been written, and no implementation has been tested at this stage.

**The final vision for LifeAPI is to become your personal digital intelligence infrastructure:** a continuously maintained, queryable record of your digital behavior that other applications and AI systems can use—with your permission—to understand how you spend your time, whether it aligns with your intentions, and where meaningful improvements are possible.