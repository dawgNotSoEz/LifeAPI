# LifeAPI

**Just want to use LifeAPI?** [Download the Windows app](https://github.com/dawgNotSoEz/LifeAPI/releases/download/v0.1.0-preview.2/LifeAPI-Desktop.exe) · [Start here for Windows, Android and Firefox](START-HERE.md)

The rest of this README covers development and hosting your own server.

LifeAPI records which apps you use and for how long. You can review activity on one PC, or pair devices with a private server for a shared timeline, focus metrics, goals and reports.

**Start here** · [Monitoring guide](MONITORING.md) · [Deployment](DEPLOYMENT.md) · [Current verification status](PROJECT_STATUS.md)

## Run on Windows

For local tracking you need Git and Python 3.12 with Tk. Docker, a phone and an account are optional. From PowerShell in the repository root, run the setup once.

```powershell
.\scripts\setup\foundation.ps1 -SkipDatabase
.\Start-LifeAPI.cmd --check
```

Setup creates the virtual environment, installs dependencies and checks the project. It does not start tracking.

| What you want | What to open |
| --- | --- |
| Start monitoring and see today's totals | [Start-LifeAPI.cmd](Start-LifeAPI.cmd) |
| Review saved history without starting a monitor | [View-Activity.cmd](View-Activity.cmd) |
| Start a new monitor paused | Run `.\Start-LifeAPI.cmd --paused` |
| Reopen the viewer | Left-click the LifeAPI tray icon or right-click and choose **Open LifeAPI** |
| Pause, resume, export or stop | Right-click the LifeAPI icon in the notification area |

Double-click the launchers in your local checkout. The monitor uses the installed Windows executable when available and otherwise runs from source. The viewer refreshes every second. Use **Previous**, **Next** and **Today** to browse by local date. Closing the viewer leaves the monitor running. Choose **Exit** in the tray to stop it. Automatic startup is off.

Windows saves executable names and timing under `%LOCALAPPDATA%\LifeAPI`. It skips idle time after two minutes by default. See [Windows controls](apps/windows-agent/README.md) to exclude apps or adjust idle limits. Controller-only games can appear idle if Windows reports no input.

## Other collectors

| Platform | Capabilities | Current limits |
| --- | --- | --- |
| [Android](apps/mobile/README.md) | App usage, screen changes, offline history and optional scroll counts | ARM64 release checked. Galaxy A36 installation, background behavior and offline recovery still need device testing. |
| [Firefox](apps/browser-extension/README.md) | Matches focused website domains to Windows Firefox sessions without adding extra desktop time | Temporary extension installation. Distribution signing is pending. |
| [Linux](MONITORING.md#linux-desktop-preview) | Local foreground app timing and the desktop viewer | X11 preview. Live Linux testing is pending. Wayland and Linux server sync are unsupported. |

On Android, grant **Usage Access** and choose **Start tracking**. Accessibility is optional for scroll counts. Phone sync requires trusted HTTPS. Build instructions and signed APK checks are in the mobile guide. Personal builds and signing keys stay outside Git.

## Run the optional LifeOS dashboard

The dashboard reads completed sessions from the API. Local PC history appears after the collector pairs and syncs. Use Python 3.12, Docker Desktop with Linux containers, and Node.js 24. Start Docker and run these commands from the repository root in separate PowerShell terminals.

**1. Start PostgreSQL and the API.** Run the owner creation command only on first setup.

```powershell
.\scripts\setup\foundation.ps1
.\.venv\Scripts\python.exe -m backend.database.connect
.\.venv\Scripts\python.exe -m backend.authentication.owner
.\.venv\Scripts\python.exe -m uvicorn backend.api.main:create_app --factory --no-access-log
```

**2. Sync Windows history.** Launch the monitor first so its database exists. Pair once, then leave the watch command running while you want uploads.

```powershell
$base = 'http://127.0.0.1:8000/api/v1'
.\.venv\Scripts\python.exe -m apps.windows-agent.sync $base --action pair
.\.venv\Scripts\python.exe -m apps.windows-agent.sync $base --action watch
```

**3. Start the dashboard.** Install dependencies on first setup and rebuild after changes.

```powershell
$env:LIFEAPI_API_URL = 'http://127.0.0.1:8000/api/v1'
Set-Location apps/dashboard
npm ci
npm run build
npm start
```

Open [LifeOS](http://127.0.0.1:3000/) and sign in with the owner password. Switch between apps to complete a session, then refresh after sync. If the timeline is empty, check the date and the last sync under **Devices**. Ollama is optional. Deterministic analytics work without a model.

To stop the local server components, press Ctrl+C in each terminal and run `docker compose stop` from the repository root. The Windows tray monitor has its own Exit control.

## Privacy and maintenance

LifeAPI does not capture keystrokes, screenshots, clipboard contents or message text. The optional Firefox collector records hostnames and timing, excludes private windows and discards paths and queries. Activity databases and exports contain sensitive history. Keep them private.

- [Privacy](PRIVACY.md) and [security](SECURITY.md) describe collection boundaries and credentials.
- [Deployment](DEPLOYMENT.md) covers packaging, private HTTPS, encrypted backups, retention and recovery.
- [Testing](TESTING.md) and [troubleshooting](TROUBLESHOOTING.md) cover verification and common failures.
- [Architecture](ARCHITECTURE.md), [API](API.md) and [changelog](CHANGELOG.md) document the implementation.
