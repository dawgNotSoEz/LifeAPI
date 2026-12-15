$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '../..')
try {
    $python = '.\.venv\Scripts\python.exe'
    & $python -m pip install -q -r apps/windows-agent/requirements.txt -r scripts/deployment/requirements.txt
    if ($LASTEXITCODE) { throw 'Packaging dependencies unavailable' }
    & $python -m PyInstaller --onefile --windowed --icon "$PWD\apps\desktop\lifeapi.ico" --add-data "$PWD\apps\desktop\lifeapi.ico:apps/desktop" --noconfirm --log-level WARN --name LifeAPI --specpath .tools --paths . --hidden-import apps.windows-agent.agent --hidden-import apps.windows-agent.sync --collect-data tzdata --add-data "$PWD\apps\windows-agent\migration_001.sql:apps/windows-agent" --add-data "$PWD\apps\windows-agent\migration_002.sql:apps/windows-agent" scripts/deployment/tray.py
    if ($LASTEXITCODE) { throw 'Windows packaging failed' }
    & $python -m PyInstaller --onefile --windowed --icon "$PWD\apps\desktop\lifeapi.ico" --add-data "$PWD\apps\desktop\lifeapi.ico:apps/desktop" --noconfirm --log-level WARN --name LifeAPI-Desktop --specpath .tools --paths . --hidden-import apps.windows-agent.agent --hidden-import apps.windows-agent.sync --collect-data tzdata --add-data "$PWD\apps\windows-agent\migration_001.sql:apps/windows-agent" --add-data "$PWD\apps\windows-agent\migration_002.sql:apps/windows-agent" scripts/deployment/desktop.py
    if ($LASTEXITCODE) { throw 'Desktop packaging failed' }
    $check = Start-Process -WindowStyle Hidden -FilePath '.\dist\LifeAPI-Desktop.exe' -ArgumentList '--self-check' -Wait -PassThru
    if ($check.ExitCode) { throw 'Desktop startup check failed' }
    & $python -c "from pathlib import Path; from scripts.diagnostics.firefox import package; package(Path('dist/LifeAPI-Firefox.xpi'))"
    if ($LASTEXITCODE) { throw 'Extension packaging failed' }
} finally {
    Pop-Location
}
