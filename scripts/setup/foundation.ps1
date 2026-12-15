param([switch]$SkipDatabase)
$ErrorActionPreference = 'Stop'
function Invoke-LifeApiCommand([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with exit code $LASTEXITCODE" }
}
Push-Location (Join-Path $PSScriptRoot '../..')
try {
    $python = '.\.venv\Scripts\python.exe'
    if (!(Test-Path $python)) {
        Invoke-LifeApiCommand python @('-m','venv','.venv')
    }
    Invoke-LifeApiCommand $python @('-c','import sys; sys.exit(0 if sys.version_info[:2]==(3,12) else "Python 3.12 required")')
    Invoke-LifeApiCommand $python @('-m','pip','install','-q','-r','requirements.txt')
    if ($env:OS -eq 'Windows_NT') {
        Invoke-LifeApiCommand $python @('-m','pip','install','-q','-r','apps/windows-agent/requirements.txt')
    }
    Invoke-LifeApiCommand $python @('-m','pip','check')
    Invoke-LifeApiCommand $python @('-m','packages.configuration.setup')
    Invoke-LifeApiCommand $python @('-m','ruff','check','.')
    Invoke-LifeApiCommand $python @('-m','ruff','format','--check','.')
    Invoke-LifeApiCommand $python @('-m','pytest','-q')
    if (!$SkipDatabase) {
        Invoke-LifeApiCommand docker @('compose','config','-q')
        Invoke-LifeApiCommand docker @('compose','up','-d','--wait')
        Invoke-LifeApiCommand $python @('-m','scripts.diagnostics.database')
    }
} finally {
    Pop-Location
}
