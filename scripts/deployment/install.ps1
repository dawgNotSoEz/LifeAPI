param([string]$InstallRoot = (Join-Path $env:LOCALAPPDATA 'Programs/LifeAPI'))
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path (Join-Path $PSScriptRoot '../../dist/LifeAPI.exe')).Path
if (Test-Path -LiteralPath $InstallRoot) { throw 'Install directory already exists. Remove the previous installation first.' }
$directory = New-Item -ItemType Directory -Path $InstallRoot
$target = Join-Path $directory.FullName 'LifeAPI.exe'
Copy-Item -LiteralPath $source -Destination $target
$hash = (Get-FileHash -LiteralPath $source).Hash
if ((Get-FileHash -LiteralPath $target).Hash -ne $hash) { throw 'Executable copy verification failed.' }
Set-Content -LiteralPath (Join-Path $directory.FullName 'lifeapi.sha256') -Value $hash
Write-Output "Installed at $target. Tracking has not been started."
