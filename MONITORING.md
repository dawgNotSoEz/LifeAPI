# Personal activity monitoring

## Windows

Left-click the tray icon or right-click and choose **Open LifeAPI** to
restore the viewer without changing tracking state. The local viewer shows
focused time and estimated parallel app use separately. See the
[Windows policy guide](apps/windows-agent/README.md) for the exact filters.

After setup, double-click Start-LifeAPI.cmd to open the tray monitor and
viewer. The launcher prefers the installed executable and otherwise uses
the Python collector. It reuses a running monitor and respects a saved
pause. Run `./Start-LifeAPI.cmd --check` for a setup check without launching.
Use `./Start-LifeAPI.cmd --paused` for a new paused instance. This flag
only affects that launch. Choose Pause in the tray to persist a pause.
For history alone use View-Activity.cmd.

For the optional packaged installation, run scripts/deployment/install.ps1 once after packaging. Launch
`%LOCALAPPDATA%\Programs\LifeAPI\LifeAPI.exe` when you want tracking.
It runs in the notification area, sometimes under the hidden icons arrow.
There is no automatic startup. Choose Pause, Private mode, Resume tracking
or Exit from the tray. Windows needs no elevation or special permission.

Double-click View-Activity.cmd in the configured checkout for today's local
app totals. It reads SQLite every second. Closing it leaves the tray
monitor running. The browser dashboard requires separate pairing and sync
as described in [Deployment](DEPLOYMENT.md). Neither is needed here.

On Windows and Linux, use Previous and Next to browse stored days. Today
returns to live updates and follows the local date across midnight. A
session spanning midnight contributes only its overlap with each day.

The collector stores foreground executable names and times locally, with a
default two-minute idle cutoff. It cannot distinguish a game played with a
controller from inactivity if Windows reports no input. See the
[policy guide](apps/windows-agent/README.md) for exclusions and idle overrides.
Protect the local database and exported files as personal records.

## Android

Copy dist/LifeAPI-Android.apk to the phone and open it. If prompted, allow
installation from the chosen file manager and revoke that permission afterward.
Alternatively, with one USB debugging device authorized, run
`./scripts/deployment/install-phone.ps1` in PowerShell. The script checks
the signature, installs or updates the app and opens it. It grants no permissions.

1. Tap Open Usage Access settings, enable LifeAPI and return.
2. Enter any excluded package IDs and tap Start tracking.
3. For scroll counts only, tap Optional scroll settings and enable the
   LifeAPI accessibility service. Leave it off for basic app and screen usage.
4. Switch apps, then use Refresh summary to see completed sessions.
   Scheduled collection can take 15 minutes or longer. Internet permission
   is automatic. Sync requires pairing with a trusted HTTPS server.

Pause in LifeAPI before changing exclusions. Revoke special access in Android
settings to withdraw permission. See [phone checks](apps/mobile/README.md).

## Linux desktop preview

Use a native systemd X11 session with loginctl, xdotool, xprintidle,
Python 3.12, Tk and pydantic from requirements.txt. Run from the repository
root in a virtual environment as your own user.

    python -m apps.desktop.linux

Stop with Ctrl+C. In another terminal run `python -m apps.desktop.view`.
The monitor reads the active window PID and executable basename, lock hint
and idle time. Apps without a readable PID are skipped. Lock detection
depends on the desktop publishing LockedHint. Stop before sensitive work.
Edit ~/.local/share/LifeAPI/policy.json while stopped to exclude executable
basenames. Local SQLite records persist until removed by the owner.
Wayland, Linux backend synchronization and a Linux tray are unsupported.
Live Linux verification is pending.
