param([switch]$ReuseDashboard)
$ErrorActionPreference = "Stop"
Set-Location (Resolve-Path "$PSScriptRoot/../..")
$python = "$PWD/.venv/Scripts/python.exe"
function Invoke-HostPython {
    & $python @args
    if ($LASTEXITCODE -ne 0) { throw "Host build failed" }
}
if (!$ReuseDashboard) { Invoke-HostPython -m scripts.deployment.host_dashboard }
Invoke-HostPython -m scripts.deployment.host_postgres
Invoke-HostPython -m PyInstaller --noconfirm --onefile --windowed --noupx --name LifeAPI-Host `
    --paths "$PWD" --specpath .tools --icon "$PWD/apps/desktop/lifeapi.ico" `
    --add-data "$PWD/.tools/host-dashboard:host-dashboard" `
    --add-data "$PWD/.tools/postgres-16.16:postgres-16.16" `
    --add-data "$PWD/docs/host-licenses:host-licenses" `
    --add-data "$PWD/backend/database/migrations/*.py:backend/database/migrations" `
    --add-data "$PWD/backend/database/migrations/versions/*.py:backend/database/migrations/versions" `
    --collect-submodules backend.database --collect-submodules uvicorn `
    --hidden-import sqlalchemy.dialects.postgresql.psycopg --collect-all psycopg_binary `
    --collect-data tzdata --hidden-import win32crypt --exclude-module pytest `
    scripts/deployment/host.py
$exe = Resolve-Path dist/LifeAPI-Host.exe
foreach ($pass in 1..2) {
    $result = Start-Process -FilePath $exe -ArgumentList '--self-check' -WindowStyle Hidden -Wait -PassThru
    if ($result.ExitCode -ne 0) { throw "Host check $pass failed. Inspect dist/LifeAPI-Host.check.log" }
}
$hash = (Get-FileHash $exe).Hash.ToLowerInvariant()
"$hash  LifeAPI-Host.exe" | Set-Content dist/Host-SHA256SUMS.txt -Encoding ascii
