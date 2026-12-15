# LifeAPI for Firefox

This test extension runs on the PC hosting the local API. Pair the Windows collector first and apply the database migrations. From about:debugging choose This Firefox, then Load Temporary Add-on and select manifest.json. It opens its settings. Enter the local API address with a numeric IPv4 loopback host and /api/v1 suffix and sign in. If multiple desktops are paired, select one and re-enter the password. Configure domain exclusions and enable tracking explicitly.

Only active HTTP(S) hostnames and timing are buffered. Paths, queries, fragments and titles do not enter the queue. Excluded domains cover their subdomains. Private mode is disabled in the manifest and checked in code. Idle or focus loss closes a segment. One-minute checkpoints limit recovery to the last observation. Sync retries on alarms. An IndexedDB CryptoKey protects the token at rest, with the ciphertext in extension storage. Anyone controlling the browser profile may still access activity. Temporary add-ons can lose state when removed. Sync before unloading.

The local API accepts browser.session.completed events and exposes intersections with Firefox desktop sessions at GET /api/v1/activity/websites. Matching is evaluated at query time so out-of-order arrivals work. These intervals never increase desktop time. The extension has no access to arbitrary remote API hosts. The signing and distribution stage is pending.

## Domain exclusions

Exclusions accept comma-separated bare domains such as `example.org, bücher.example`.
Case, international names and a final DNS dot are normalized, and each entry
covers subdomains. Invalid settings pause collection and preserve the previous
list. Correct URLs, paths or wildcard entries and enable tracking again.
Malformed hosts are skipped before queueing so the server can accept the batch.

## Tests

From the repository root run node --test apps/browser-extension/tests/core.test.cjs. For an isolated native run use a virtual environment under .tools/firefox-tests with selenium==4.55.0. Use Selenium Manager to cache the Windows geckodriver under .tools/selenium. Run python -m scripts.diagnostics.firefox with the main virtual environment. The test uses a fresh Firefox profile, a disposable local database and a loopback tab. It verifies authentication, encrypted credential retrieval, queueing and domain-only ingestion.
