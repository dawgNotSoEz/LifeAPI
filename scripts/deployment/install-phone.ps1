param([switch]$VerifyOnly)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$sdk = "$root/.tools/android"
$apk = "$root/dist/LifeAPI-Android.apk"
$adb = "$sdk/platform-tools/adb.exe"
& "$sdk/build-tools/37.0.0/apksigner.bat" verify $apk
if ($LASTEXITCODE) { throw 'Android signature verification failed.' }
Write-Output 'Release APK signature verified.'
$python = "$root/.venv/Scripts/python.exe"
Push-Location -LiteralPath $root
try {
    & $python -c "import sys; from pathlib import Path; from scripts.diagnostics.apk import verify; verify(Path(sys.argv[1]), Path(sys.argv[2]), 'com.lifeapi')" $sdk $apk
    if ($LASTEXITCODE) { throw 'Release APK content verification failed.' }
} finally {
    Pop-Location
}
$manifest = & "$sdk/build-tools/37.0.0/aapt2.exe" dump badging $apk
if ($LASTEXITCODE) { throw 'Unable to read Android release manifest.' }
if (!($manifest -cmatch "^launchable-activity: name='com\.lifeapi\.MainActivity'")) {
    throw 'Unexpected launch activity.'
}
$allowed = @(
    'android.permission.INTERNET'
    'android.permission.PACKAGE_USAGE_STATS'
    'android.permission.WAKE_LOCK'
    'android.permission.ACCESS_NETWORK_STATE'
    'android.permission.RECEIVE_BOOT_COMPLETED'
    'android.permission.FOREGROUND_SERVICE'
    'com.lifeapi.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION'
)
foreach ($line in $manifest) {
    if ($line -cmatch '^uses-permission') {
        if ($line -cnotmatch "^uses-permission: name='([^']+)'" -or $Matches[1] -cnotin $allowed) {
            throw "Unreviewed permission declaration. $line"
        }
    }
}
Write-Output 'Launch activity and permission allowlist verified.'
if ($VerifyOnly) { return }
& $adb -d install -r $apk
if ($LASTEXITCODE) { throw 'Connect one authorized USB phone. Check the phone for an installation prompt.' }
& $adb -d shell am start -n com.lifeapi/.MainActivity
if ($LASTEXITCODE) { throw 'Open LifeAPI manually on the phone.' }
Write-Output 'Enable Usage Access on the phone and choose Start tracking. Scroll counting is optional.'
