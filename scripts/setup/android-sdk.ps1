# Project-local SDK setup. Review the Android SDK license when prompted.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$tools = Join-Path $root '.tools'
$sdk = Join-Path $tools 'android'
$cli = Join-Path $sdk 'cmdline-tools/latest/bin/android.exe'
if (!(Test-Path $cli)) {
    New-Item -ItemType Directory -Force "$sdk/cmdline-tools" | Out-Null
    $zip = Join-Path $tools 'commandlinetools-win-17093898.zip'
    Invoke-WebRequest 'https://dl.google.com/android/repository/commandlinetools-win-17093898_latest.zip' -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne '38B020BC7228564CED7CA5657410569F2528E1A64D4987D9A3EB5CA19C2FDF4A') {
        throw 'Android tool archive checksum mismatch'
    }
    $stage = New-Item -ItemType Directory -Path (Join-Path $tools ([guid]::NewGuid().ToString()))
    tar -xf $zip -C $stage.FullName
    if ($LASTEXITCODE) { throw 'Android CLI extraction failed' }
    Move-Item -LiteralPath (Join-Path $stage.FullName 'cmdline-tools') -Destination "$sdk/cmdline-tools/latest"
}
$previous = $env:ANDROID_USER_HOME
try {
    $env:ANDROID_USER_HOME = Join-Path $tools 'android-user'
    & $cli --no-metrics "--sdk=$sdk" sdk install 'platform-tools' 'platforms;android-37.0' 'build-tools;36.0.0' 'build-tools;37.0.0' 'ndk;28.2.13676358' 'cmake;3.22.1'
    if ($LASTEXITCODE) { throw 'SDK setup failed' }
    foreach ($item in 'platform-tools/adb.exe','platforms/android-37.0/android.jar','build-tools/36.0.0/aapt.exe','build-tools/37.0.0/apksigner.bat','ndk/28.2.13676358/source.properties','cmake/3.22.1/bin/cmake.exe') {
        if (!(Test-Path (Join-Path $sdk $item))) { throw "Missing SDK component $item" }
    }
} finally {
    $env:ANDROID_USER_HOME = $previous
}
