# Changelog

## 2026-12-16 · Windows preview 2

- Left-click the tray icon or select Open LifeAPI to restore the viewer.
- The redesigned local viewer refreshes every second and separates focus from estimated concurrent app usage.
- Windows filters common utilities and keeps parallel activity local.

## 2026-12-15

- Added a Windows launcher and day navigation for the Windows and X11 viewer.
- Added Android release checks before USB installation and safer Firefox domain exclusions.
- Added optional scheduled backups, authenticated archive checks and PostgreSQL restore diagnostics.
- Hardened Windows credential replacement, retention and dashboard sign-out during outages.

## 2026-12-14 · Foundation

Initialized the monorepo, preserved specifications, introduced event schema v1, added local PostgreSQL setup, credential generation, contract tests and CI.
- M1 added the Windows agent, local recovery queue and live smoke test.
- M2 added authenticated ingestion, device management, replay-safe upload and PostgreSQL integration checks.
- M3 added authenticated LifeOS activity, date and device filters, timeline, exports and browser verification.
- M4 built and verified the Android preview package. Real phone verification deferred by the owner.
- M5 added the domain-only Firefox agent, durable buffering and query-time desktop correlation.
- M6 added unique-time reconciliation, historical comparison, owner corrections and attention estimates.
- M7 added optional Android scroll counts, evidence-aware pattern review, explicit feedback and break reminders.
- M8 added scheduled goals, focus blocks, planned rest, configurable scoring and measured progress.
- M9 added evidence-bound local model selection, reports and deterministic fallback.

- M10 added Windows and Android packaging, Firefox test packaging, private HTTPS configuration, audited privacy cleanup, local retention and encrypted database recovery with selectable restore targets.

## 2026-12-16 · Host preview 3

Added a standalone Windows Host with owner setup, start and stop, automatic or fixed ports, dashboard launch and copyable local and phone addresses. The [setup guide](START-HERE.md) covers device pairing and the private HTTPS prerequisite.

## 2026-12-16 · Host preview 4

Redesigned LifeOS for desktop and narrow screens. Added activity highlights, hour selection, a seven-day shortcut, timeline search and paging. Corrected filtered exports, invalid date handling across tabs, stale reports and goal validation. Hardened the dashboard login relay.
