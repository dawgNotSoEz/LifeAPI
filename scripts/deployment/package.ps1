$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '../..')
try {
    $python = '.\.venv\Scripts\python.exe'
    & $python -m pip install -q -r apps/windows-agent/requirements.txt -r scripts/deployment/requirements.txt
    if ($LASTEXITCODE) { throw 'Packaging dependencies unavailable' }
    & $python -m PyInstaller --onefile --windowed --noconfirm --log-level WARN --name LifeAPI --specpath .tools --paths . --hidden-import apps.windows-agent.agent --collect-data tzdata --add-data "$PWD\apps\windows-agent\migration_001.sql:apps/windows-agent" --add-data "$PWD\apps\windows-agent\migration_002.sql:apps/windows-agent" scripts/deployment/tray.py
    if ($LASTEXITCODE) { throw 'Windows packaging failed' }
    & $python -c "from pathlib import Path; from scripts.diagnostics.firefox import package; package(Path('dist/LifeAPI-Firefox.xpi'))"
    if ($LASTEXITCODE) { throw 'Extension packaging failed' }
} finally {
    Pop-Location
}
