param([switch]$Paused)
$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '../..')
try {
    $python = '.\.venv\Scripts\python.exe'
    & $python -m pip install -q -r apps/windows-agent/requirements.txt
    if ($LASTEXITCODE) { throw 'Windows dependency installation failed' }
    $options = @('-m','apps.windows-agent.agent')
    if ($Paused) { $options += '--paused' }
    Start-Process -FilePath '.\.venv\Scripts\pythonw.exe' -ArgumentList $options -WindowStyle Hidden -WorkingDirectory (Get-Location).Path
} finally {
    Pop-Location
}
