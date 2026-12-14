param([ValidateRange(1,3650)][int]$Days = 30, [switch]$Prune, [switch]$Preview)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$python = (Resolve-Path "$root/.venv/Scripts/python.exe").Path
if (!$Preview -and !(Test-Path -LiteralPath "$env:LOCALAPPDATA/LifeAPI/backups/daily.dpapi" -PathType Leaf)) {
    throw 'Run python -m scripts.maintenance.daily --initialize first.'
}
$arguments = "-m scripts.maintenance.daily --days $Days"
if ($Prune) { $arguments += ' --prune' }
$action = New-ScheduledTaskAction -Execute $python -Argument $arguments -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Daily -At '03:00'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 30)
$principal = New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$task = New-ScheduledTask -Action $action -Trigger $trigger -Settings $settings -Principal $principal
if ($Preview) { return $task }
Register-ScheduledTask -TaskName 'LifeAPI Daily Backup' -InputObject $task
