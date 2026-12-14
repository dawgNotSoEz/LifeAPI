param([string]$InstallRoot = (Join-Path $env:LOCALAPPDATA 'Programs/LifeAPI'))
$ErrorActionPreference='Stop'
$dir = Get-Item -LiteralPath $InstallRoot
if (!$dir.PSIsContainer -or $dir.LinkType) { throw 'Expected a regular install directory.' }
$target = Get-Item -LiteralPath (Join-Path $dir.FullName 'LifeAPI.exe')
$marker = Get-Item -LiteralPath (Join-Path $dir.FullName 'lifeapi.sha256')
if ($marker.LinkType -or $target.LinkType -or (Get-FileHash -LiteralPath $target.FullName).Hash -ne (Get-Content -LiteralPath $marker.FullName -Raw).Trim()) {
    throw 'Unexpected installation contents. Nothing removed.'
}
Remove-Item -LiteralPath $target.FullName
Remove-Item -LiteralPath $marker.FullName
if (!(Get-ChildItem -LiteralPath $dir.FullName -Force)) { Remove-Item -LiteralPath $dir.FullName }
Write-Output 'Removed verified program files only. Personal data and signing credentials retained.'
