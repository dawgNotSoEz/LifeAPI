param([switch]$VerifyOnly)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$sdk = "$root/.tools/android"
$apk = "$root/dist/LifeAPI-Android.apk"
$adb = "$sdk/platform-tools/adb.exe"
& "$sdk/build-tools/37.0.0/apksigner.bat" verify $apk
if ($LASTEXITCODE) { throw 'Android signature verification failed.' }
Write-Output 'Release APK signature verified.'
if ($VerifyOnly) { return }
& $adb -d install -r $apk
if ($LASTEXITCODE) { throw 'Connect one authorized USB phone. Check the phone for an installation prompt.' }
& $adb -d shell am start -n com.lifeapi/.MainActivity
if ($LASTEXITCODE) { throw 'Open LifeAPI manually on the phone.' }
Write-Output 'Enable Usage Access on the phone and choose Start tracking. Scroll counting is optional.'
