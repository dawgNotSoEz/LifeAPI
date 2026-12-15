@echo off
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (
  echo Run the Windows setup in README.md first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m scripts.deployment.start_desktop %*
if errorlevel 1 (
  pause
  exit /b 1
)
