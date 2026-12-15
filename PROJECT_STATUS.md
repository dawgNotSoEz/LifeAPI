## LifeOS dashboard and Host preview 4 · 2026-12-16

Updated apps/dashboard, host browser diagnostics and onboarding. No new runtime dependencies or schema changes. The production Windows dashboard passed two Chromium walkthroughs using isolated PostgreSQL and deterministic API events. Checks covered authentication, pairing fixtures, cross-device totals, website matching, dates, drill-down, filtered export, corrections, preferences, feedback, goals, weights, report periods, revocation and logout. Inspected desktop and phone-width screenshots. The separate sign-out outage check passed. Local checks passed 93 Python tests, 18 dashboard tests, TypeScript, Ruff and two packaged EXE startup/restart checks.

The first packaging attempt overlapped a running test cluster and Windows locked the staged postgres.exe. Repackaging after shutdown passed. Run staging and browser checks sequentially. No performance benchmark in this update. Browser tests used Chromium and deterministic reports. Live Ollama responses, physical phone sync and other browser engines remain unverified. Close the previous Host before opening preview 4 under the same Windows account.

## Windows Host preview 3 · 2026-12-16

LifeAPI Host packages the existing LifeOS dashboard and FastAPI with Node 24.18.0 and PostgreSQL 16.16 for Windows x64. See apps/host, scripts/deployment/host*.py, package-host.ps1, the dashboard build switch and tests/test_host*.py. Auto reuses a local port or finds a free one. Manual selection reports conflicts. The database is per Windows account and independent of Docker.

Both local Python runs passed 93 tests. Ruff passed after formatting. Both unsigned EXE checks passed, including owner login through the UI relay and direct API, same-port restart, cookie authentication, origin rejection, port conflict, static assets and shutdown. One snapshot during a packaged check showed approximately 227 MiB combined private memory across the host, Node and PostgreSQL. This is neither a peak nor a gaming benchmark.

Only loopback is enabled. Phone HTTPS requires an existing private proxy. Physical phone testing remains deferred. Cold startup on a clean second PC, long-running resource use, forced termination, portable backups and full device sync against this package remain unverified. Next verification covers these scenarios and real Galaxy A36 pairing.

## Windows preview 2 · 2026-12-16

Added tray reopen and restore, a pulse icon, one-second viewer refresh,
focused and alongside columns, and a main-window sampler. Windows checks
for focus switches every 250 ms. Companion estimates are local only and
cascade with their parent session. Old databases remain readable.

Both local runs passed 76 Python tests and Ruff checks. Both packaged
viewer self-checks passed. A five-second live check found ChatGPT in
focus, with Discord and Valorant alongside and no other rows. The next
sample saw no active sessions after the idle cutoff. Verified the new
running packaged tray could reopen the viewer. Two monitor-only working
set samples were 60.6 and 60.9 MiB. Short CPU samples were below reporting
resolution. Sustained performance and controller-only play remain unverified.
Visible and recently focused apps may be inactive even when counted.

## Desktop preview and shared activity dashboard · 2026-12-16

Added a standalone Windows viewer with optional tray startup, graphical
pairing, protected key reuse and periodic upload while connected. Added
per-device totals and matched Firefox domains to the shared dashboard.
See START-HERE.md for downloads and DEPLOYMENT.md for the separate server.

Two passes succeeded with 60 Python tests, 11 dashboard tests and the
production Chromium scenario. The browser used synthetic intervals on
a disposable API to verify 90 Windows seconds plus 30 Android seconds
with a nested 45-second site, then isolated the phone. Windows DPAPI
pairing, saved key reuse, rotation and queue drain passed against FastAPI.
The packaged viewer startup and paused tray checks passed twice with no
activity recorded. APK integrity checks passed twice. Windows is unsigned,
Firefox installation is temporary, Android Firefox is app-only and a
physical phone and live Linux desktop still require verification.

## M10 collector launch and packaging review · 2026-12-15

Added Start-LifeAPI.cmd and Windows setup dependencies. The viewer now
supports previous days and caps today's totals at the current time.
Android installation checks release identity, permissions and content.
Firefox normalizes exclusions and pauses when settings are invalid.

Two local passes each succeeded with 59 Python tests, 9 dashboard tests,
7 extension tests, TypeScript, Ruff, pip check, launcher prerequisites,
hidden Tk navigation and release APK checks. The first tray probe expected a
persistent marker from --paused. Inspection showed it is process-local.
Two corrected isolated runs confirmed tray startup, zero sessions and
clean shutdown. The rebuilt XPI matched the seven packaged files twice.
No personal tracking started during these checks. The user's monitor was
not running at inspection. Windows automatic startup remains disabled.

The physical Galaxy A36 check is deferred. Native X11, Firefox signing,
private network deployment, scheduled execution and sustained benchmarks
remain open. No release readiness claim is made.

## M10 Windows synchronization credentials · 2026-12-15

Reproduced two failures in isolated tests. An empty queue could send a
heartbeat with another collector's credential, and rotation could replace
an unrelated device.new file. Sync now checks the local identity before
sending anything and flushes encrypted credentials in a unique staging
directory before atomic replacement. Real Windows DPAPI tests covered
decryption and a failed replacement with temporary files. All 57 Python
tests passed twice. Ruff passed after refactoring. Native PostgreSQL
recovery, replay and rotated upload passed again and the cluster stopped.
No personal credentials or running collector settings changed.

## M10 production dashboard authentication verification · 2026-12-15

Built a separate production copy with one worker. Headless Chromium passed
normal and failed logout against a temporary FastAPI instance three times.
The final two runs also verified opaque-origin rejection and that only the
session affected by a forced 503 remained in SQLite. Both paths cleared
the browser cookie and stayed signed out after reload. The outage displayed
the revocation warning. Ruff and Prettier passed. Added the check to CI,
which has not run remotely. No owner services or tracking were restarted.

## M10 dashboard session handling · 2026-12-15

Four regression checks initially failed for opaque origins, scheme mismatches,
missing API configuration and offline logout. The dashboard now validates
the full browser origin, requires an explicit API destination and expires
the cookie locally if upstream logout fails. The login screen warns when
revocation is unconfirmed. Moved this checkout's loopback URL into ignored
apps/dashboard/.env.local. All nine dashboard tests and TypeScript passed,
including HTTPS proxy cookie coverage. Browser verification and a fresh
production build remain pending. No running service was restarted.

## M10 application recovery · 2026-12-15

Two isolated PostgreSQL 16.2 runs passed using the migrated application
schema, in-process FastAPI and a temporary Windows collector database.
A daily snapshot preserved the original activity response. The restored
API rejected both old tokens, accepted fresh owner login and device
rotation, and received a new session. The second run also replayed the
original upload after rotation and verified two total sessions. Both
clusters stopped. All 55 Python tests and diagnostic Ruff checks passed.
These checks use synthetic records and the native fixture transport.
Windows task triggering and Docker streaming remain unverified.

## M10 live PostgreSQL recovery · 2026-12-15

Ran the shared recovery exercise against an isolated native PostgreSQL 16.2
cluster using optional pgserver 0.1.4 binaries. The recovered snapshot had
two original rows while the source retained three. Both credential tables
restored empty. A new snapshot from the recovered database restored four
rows. The temporary server stopped and no postgres process remained.
All 55 Python tests and Ruff checks on the diagnostics passed.

This build of initdb required a temporary password file. Native pg_restore
failed on piped input but accepted the same bytes by filename. The diagnostic
uses file transport for synthetic data only. Production streaming is unchanged.
Docker transport and scheduled execution still need verification. No Docker
startup, task registration or changes to the owner's monitor were required.

## M10 scheduled backups · 2026-12-15

Implemented opt-in Windows daily scheduling, user DPAPI protection,
same-day retry verification and configurable archive expiry. Deletion
requires explicit opt-in. Task Scheduler constructed the preview successfully.
All 55 Python tests passed, including a real temporary DPAPI round trip and
isolated archive tests with a substitute dump producer. Ruff passed on new
Python files. No task was registered or personal archive modified. Scheduled
execution and PostgreSQL restore remain unverified while Docker is off.

## M10 offline archive verification · 2026-12-15

Reproduced publication of an empty dump when the producer exited successfully.
Backup now authenticates the saved file before publication and rejects empty
dumps. Restore uses the same check. Added a standalone verify command.
All 53 Python tests passed, then all five backup tests passed again. Ruff
lint passed. Windows getpass waited for a console during a piped-input test.
With only the password prompt substituted, fresh CLI processes returned 0
for an authenticated sample and 1 after truncation. Live PostgreSQL restore
remains pending while Docker is off. Scheduled backups remain outstanding.

## M10 Windows retention follow-up · 2026-12-15

Reproduced a preview counting 301 eligible rows when only 300 were closed
in a deliberately inconsistent test database. Both operations now require
a completed session. Preview uses a read-only count and cleanup processes
256 identifiers at a time in one transaction. Verified concurrent preview,
rollback after a late failure and preservation of the active row.
All 52 Python tests passed. Six collector tests passed again after formatting,
and Ruff lint and format checks passed with caching disabled. The installed
database preview reported zero eligible rows. No personal records were deleted.
Docker remains off and the live restore check remains pending.

## M10 backup integrity follow-up · 2026-12-15

Reproduced a malformed final block length reaching the database creation
command with a deliberately nonexistent executable. The reader accepted a
short read because the remaining authentication tag was valid. It now
checks salt, length and ciphertext sizes before accepting each record.
The regression passed with all 51 Python tests and both changed Python
files passed Ruff lint and formatting. No archive format change.
The live restore exercise remains pending. Docker Desktop was off and
starting it also launches an unrelated container on this host.

## Owner-requested desktop and phone monitoring · 2026-12-15

Installed and started the existing packaged Windows tray monitor for the owner.
Read-only SQLite checks showed growth from 3 to 9 real sessions. Combined
working set sampled around 64 MiB, with no sustained benchmark or hard limit.
Added a local Tk viewer and an X11-only Linux collector using the shared
policy engine. See MONITORING.md for dependencies and privacy controls.
Eight desktop tests passed twice, Ruff passed after a logger correction,
and the viewer opened and refreshed against live Windows history.

Added USB installation for the existing Android release. APK verification
and three JUnit tests against compiled release classes passed. No phone
was connected. Samsung consent, offline sync and native X11 verification
remain open. No automatic startup or pairing was enabled. M10 restore
verification remains pending. Docker Desktop was returned to stopped.

# Milestone 0 · Foundation accepted · 2026-12-14

A clean export of the Git index installed requirements.txt in a fresh Python 3.12 virtual environment and passed dependency, lint, format and contract checks. The main workspace repeated these checks with live PostgreSQL. Both runs passed 16 tests with zero failures.

## Delivered

- Git monorepo with component directories, original blueprint, directive, continuation, implementation plan and operating guides.
- packages/events.py and two generated v1 JSON schemas covering 24 event types. Tests check serialization, schema drift, invalid inputs, server ownership of receipt times and local credential handling.
- packages/configuration/setup.py, .env.example, docker-compose.yml, scripts/setup/foundation.ps1 and scripts/diagnostics/database.py. Generated credentials remain untracked. The development service is bound to 127.0.0.1 on port 5432.
- pyproject.toml, requirements.txt, tests/test_foundation.py and .github/workflows/foundation.yml. Dependencies include Pydantic, pydantic-settings, tzdata, pytest and Ruff.

## Environment and verification

Git 2.54, Python 3.12.7, Node 24.18, Docker Engine 29.10.1 and Compose 5.1.4 detected. Firefox and Tailscale present. adb and Ollama were absent from PATH. Recheck availability at M4 and M9.

Docker initially returned HTTP 500 during startup. After the engine became ready, Compose pulled PostgreSQL 16 Alpine, reported healthy and returned the expected database and role over authenticated TCP. The verification script passed again on the existing volume.

Hosted CI has not run. No telemetry, backend endpoints, application tables, dashboard or performance benchmarks exist yet. No owner action required for M0.

## Next

M1 Windows collector per AGENTS.md §8. Start with privacy exclusions, foreground and idle observations, then session transitions and SQLite checkpoints. Verify real activity and forced-termination recovery before synchronization.

## M1 · Windows collector gate passed

apps/windows-agent contains native foreground, idle, WTS and power callbacks, a tray menu, configurable privacy exclusions, SQLite WAL migration, local JSONL export and durable completed-event queue. See scripts/development/windows.ps1 and scripts/diagnostics/windows_smoke.py. Added pywin32, psutil and tzlocal. The tray uses native Shell_NotifyIcon to avoid an extra GUI thread.

20 tests passed with zero failures including exclusions, timing, gaps, recovery and atomic rollback. Two temporary native runs successfully recovered real activity after forced termination. The second measured the worker at 38.7 MiB RSS and 0.0% CPU rounded over seven seconds. This is not a sustained benchmark. No persistent tracking enabled. Physical power, lock, menu interactions and gaming impact remain unverified. Dashboard links and startup integration remain for dashboard and packaging. Next is M2 authenticated synchronization.

## M2 · Backend and synchronization gate passed

Added backend/api, backend/authentication, backend/database including Alembic 0001, Windows sync.py, tests/integration/test_api.py and scripts/diagnostics/live_sync.py. Dependencies include FastAPI, SQLAlchemy, Alembic, psycopg, Argon2, Uvicorn and HTTP clients. Updated deployment, API and security guides.

24 tests passed, zero failures. Two live runs paired through DPAPI and sent real Windows activity twice via loopback HTTP to a temporary PostgreSQL schema. Both produced one event and one reconstructed session. Fixed the first run's socket shutdown error by giving Uvicorn a duplicate handle. The repeat was clean. Live tests used ephemeral credentials and removed only the generated test schema. No permanent owner or background collector was created. PostgreSQL stopped after verification.

Limitations include local-only development, separate sync process, completed-session reconstruction only, basic last-seen health, no production hardening or automatic retention yet. No user action required for development. M3 is the authenticated web dashboard.

## M3 · Dashboard gate passed

apps/dashboard contains a strict TypeScript Next.js application, session cookie proxy, TanStack Query data fetching, Zod validation, activity summaries and Vitest and Playwright tests. Added date/device filters and quality markers in backend/api/main.py, a dashboard CI job and an optional browser step to live_sync.py.

An ambiguous database join was corrected with explicit join conditions. Next build generated CSS type declarations. All 24 Python and 2 Vitest tests passed, production build and type checking passed. Live Chromium displayed real Windows data after login and verified JSON export, 375px viewport width, timeline, device status and logout. Test services stopped. Sign-in uses an HttpOnly same-site cookie. Aggregate time is per device, so overlaps can inflate totals until M6. No category estimates or AI summaries. No deployed dashboard or persistent test data.

M4 Android requires a working Android SDK, Usage Access and eventual verification on the Galaxy A36.

## M4 · Android collector

The owner authorized local SDK installation and explicitly deferred Galaxy A36 verification so later milestones may proceed. Added the React Native app in apps/mobile, Kotlin usage reconciliation, screen events, Room schema, WorkManager scheduling, HTTPS device pairing, encrypted Android Keystore storage, private package exclusions and local summaries. The SDK, Gradle cache and generated private keys are outside source control. No emulator or phone access used. No Tailscale changes made.

The platform package was resolved as android-37.0. The initial preview manifest merge failed on a missing cleartext placeholder. Explicitly disabled cleartext traffic and repeated the build. TypeScript and three Kotlin tests passed. The Python suite passed 25 tests including Android replay, midnight overlap and device filtering. Local verified hardware behavior, signing for production and real phone sync are still outstanding.

Preview assembly, signature verification and package checks passed. Output apps/mobile/android/app/build/outputs/apk/preview/app-preview.apk is ARM64 test-signed with bundled JS, validated launch activity and selected permission checks. Gradle and vendor deprecation warnings remain. M5 can proceed under the device-test deferral.

## M5 · Firefox gate passed

Implemented apps/browser-extension, backend/database/browser.py, Alembic 0002, backend/sessions/browser.py, API and integration tests and scripts/diagnostics/firefox.py. Selenium runs outside runtime dependencies. 26 Python tests and 4 extension tests passed. Real headless Firefox paired, tracked a local tab and synchronized exactly one hostname without the query or URL path. Fixed the test to use the options page opened by the add-on because WebDriver blocked direct extension URL navigation. Repeated successfully after tightening restart handling. An out-of-order replay test verified clipping to a Firefox desktop parent without increasing desktop totals. Repeated the native Windows, PostgreSQL migration and Chromium dashboard check successfully.

The test used a temporary profile and loopback API. Personal Firefox profile untouched. Private mode and idle exclusions were exercised at unit level. Full distribution signing remains M10. No required owner actions. Next M6 deterministic analytics.

## M6 · Behavioral analytics gate passed

Added intelligence/reconciliation/metrics.py, backend/api/analytics.py, classification storage and migration 0003, attention dashboard and owner correction controls. No new dependencies. All 30 Python tests passed, including 100 randomized interval comparisons, 75 minutes of summed time versus 60 unique minutes, and uncertainty and recovery checks. Production dashboard build and TypeScript checks passed. Chromium initially selected a hidden category row. Scoped the test to the session timeline and restricted error output to avoid logging activity. The repeat passed with real Windows activity, PostgreSQL and a user correction in a disposable schema. No permanent corrections applied.

Observed fraction is activity coverage, not uptime. Classification defaults to Unknown without evidence. Scores are heuristic. No sustained benchmarks. Next M7 consumption pattern detection.

## M7 · Consumption review gate passed with device deferral

Added optional Android ScrollCounter and Room 1→2 migration, intelligence/doomscrolling/detector.py, backend/api/consumption.py, migration 0004 and dashboard feedback and break preferences. No new runtime dependencies. 33 Python, 3 Kotlin and 2 dashboard tests passed. Rebuilt and verified the preview signature, permissions and JS. Production dashboard and TypeScript passed. The second dashboard section exposed a shared selector in the browser test. Scoped it to the correction form and reran Windows, PostgreSQL and Chromium successfully.

No accessibility permission granted. Device event accuracy, actual scroll rates and battery impact remain unverified as authorized. The service requests only scroll notifications with window-content access off. Classification requires an owner-selected category. Scores use engineering assumptions, not clinical judgments. Only explicitly unplanned sessions yield time estimates. Optional reminders are dashboard-only and rate-limited per browser. Intention and schedule signals await M8.

## M8 · Goals and intentional activity gate passed

Added the Plans engine, backend goal routes, migration 0005, a Goals dashboard and goal tests. Supports one time window per plan, duration targets, app associations, priorities, timed focus, intentional rest and configurable component weights. Use multiple plans for multiple windows. Weekly suggestions allocate only confirmed unplanned time with the configured reduction, in priority order.

All 36 Python and 2 Vitest tests passed. Next production build and TypeScript passed. Live PostgreSQL and Chromium successfully created and archived an unscored rest plan and repeated the Windows upload checks. No actual personal goals added. Missing data remains unscored. Overlap with conflicting activities is ambiguous. Focus sessions monitor completed events and do not block applications. Next M9 local intelligence.

## M9 · Local intelligence gate passed

Added intelligence/ollama/reports.py, read-only analytical context in backend/api/reports.py, daily, weekly and monthly dashboard reports and tests. The model selects a supplied metric and a safe action. The backend renders all facts from deterministic results. Free-form generated numbers and actions are rejected. No model is required. Supported topics include focus, time, switching, coverage, comparisons, consumption and goal status. No arbitrary tools or open-ended causal inference.

43 Python tests passed including DST boundaries, offline fallback and invalid model responses. Two Vitest tests, Next build and TypeScript passed. Found the local Ollama executable outside PATH. Used a temporary loopback instance with a project-local 397 MB Qwen 2.5 0.5B test model, CPU inference, two threads and zero keep-alive during gaming. Live PostgreSQL, Windows and Chromium test confirmed model-backed report rendering. The temporary server and database were stopped. The normal 3B default is configurable and has not been benchmarked. No required owner action. Next M10 security and packaging.

## M10 · Security and packaging · 2026-12-15

Added Windows migration 002 and acknowledged-only cleanup, PostgreSQL audit migration 0006, privacy endpoints, Caddy configuration, packaging and signing scripts and encrypted backup and restore. See DEPLOYMENT.md for commands and limitations. New dependencies include cryptography and the Windows-only PyInstaller toolchain. Signing material is outside the repository. The owner approved local release signing. Generated local artifacts under dist are ignored by Git.

The latest run passed 47 Python tests, pip check and a loopback Caddy certificate, header and routing test. Verified the actual installed Windows executable initialized schema 2 while paused with zero sessions, then uninstalled that temporary copy. Reverified the ARM64 release APK signature and JS packaging and checked XPI archive integrity. Earlier testing restored a real PostgreSQL snapshot into a separate database and left the source intact. Updated backup publication to avoid exposing incomplete dumps and added the ability to switch the backend and later backups to a restored database. New archives omit device credentials and login sessions. Tests cover failed dumps, wrong passphrases, overwrites and database selection.

Outstanding M10 check is the expanded PostgreSQL restore test covering secret exclusion and a second backup of the restored database. Docker Desktop was off while a game was active, so it stayed off. The new check is wired into CI. Run it when Docker is available, then finish M10 and proceed to M11. No active tracking or test servers left running. The WSL cap remains 2 GB. Personal device installation, phone verification, Tailscale routing, Firefox distribution signing and sustained resource benchmarks are unverified. The phone deferral still applies.
