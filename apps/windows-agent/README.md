# Windows collector

## Focused and alongside

The active collector checks for a foreground window change every 250 ms.
It samples main-window owners and checkpoints about once per second.
An app can have only one role at a time. Alongside intervals reference
the focused session, so deleting that parent also removes those intervals.
They stay in local SQLite and are excluded from the server and JSONL export.

Windows with no resident memory, hidden or cloaked windows, tool windows,
owned popups and shell surfaces do not qualify as companions. The collector
groups main-window owners by executable basename. It skips MSI Center,
Tailscale and Razer Chroma. Pausing, locking, idle cutoff and excluded
foreground apps stop companion recording. CPU and memory readings are
transient. They are never stored in the activity database.

An eligible app qualifies for two minutes after focus. A visible app also
qualifies when it consumes at least 2% of one logical CPU over the last
sample interval. A minimized app needs recent focus within ten minutes for
this CPU rule. The optional `alongside_include` list additionally counts
these apps with a visible main window or qualifying CPU activity. Defaults
are `["valorant-win64-shipping.exe", "chatgpt.exe", "discord.exe"]`.
Use an empty list for the general rules alone. The `excluded` list takes
precedence. A visible window can be covered by another app, so overlap
is an estimate. Short switches between samples may be missed.

## Controls

Run scripts/setup/foundation.ps1 -SkipDatabase once, then scripts/development/windows.ps1 -Paused. Choose Resume tracking in the LifeAPI tray menu. Omitting -Paused starts tracking unless a persisted pause exists. Pause and private mode prevent sampling. A restart during a timed pause stays paused until explicit resume.

The collector stores executable basenames, UTC boundaries, local identifiers and end reasons under %LOCALAPPDATA%\LifeAPI. It never requests titles, command lines, key contents or screenshots. Browser activity here means only the executable. Exclude browser executables to suppress that information. Pause before editing policy.json, then resume to validate exclusions and idle_overrides keyed by executable name in seconds. Export writes sensitive completed sessions to a new local JSONL file. Exit closes the current segment.

With the agent stopped and desktop active, run .venv\Scripts\python -m scripts.diagnostics.windows_smoke to test abrupt termination in a temporary directory. A stable foreground application is needed for at least six seconds. This check does not activate any game controls or force power transitions.
