# Windows collector

Run scripts/setup/foundation.ps1 -SkipDatabase once, then scripts/development/windows.ps1 -Paused. Choose Resume tracking in the LifeAPI tray menu. Omitting -Paused starts tracking unless a persisted pause exists. Pause and private mode prevent sampling. A restart during a timed pause stays paused until explicit resume.

The collector stores executable basenames, UTC boundaries, local identifiers and end reasons under %LOCALAPPDATA%\LifeAPI. It never requests titles, command lines, key contents or screenshots. Browser activity here means only the executable. Exclude browser executables to suppress that information. Pause before editing policy.json, then resume to validate exclusions and idle_overrides keyed by executable name in seconds. Export writes sensitive completed sessions to a new local JSONL file. Exit closes the current segment.

With the agent stopped and desktop active, run .venv\Scripts\python -m scripts.diagnostics.windows_smoke to test abrupt termination in a temporary directory. A stable foreground application is needed for at least six seconds. This check does not activate any game controls or force power transitions.
