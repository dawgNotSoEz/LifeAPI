param([switch]$InstallDependencies)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$previous = @{}
foreach ($key in 'ANDROID_HOME','ANDROID_USER_HOME','GRADLE_USER_HOME','JAVA_TOOL_OPTIONS') {
    $previous[$key] = [Environment]::GetEnvironmentVariable($key)
}
Push-Location (Join-Path $root 'apps/mobile')
try {
    if (Test-Path "$root\.tools\android\platform-tools\adb.exe") {
        $env:ANDROID_HOME = "$root\.tools\android"
    }
    if (!$env:ANDROID_HOME -or !(Test-Path $env:ANDROID_HOME)) { throw 'Install Android SDK 37.0 first.' }
    $env:ANDROID_USER_HOME = "$root\.tools\android-user"
    $env:GRADLE_USER_HOME = "$root\.tools\gradle"
    $env:JAVA_TOOL_OPTIONS = '-XX:ActiveProcessorCount=2'
    if ($InstallDependencies -or !(Test-Path node_modules)) {
        npm ci --no-fund --no-audit
        if ($LASTEXITCODE) { throw 'Mobile dependency installation failed' }
    }
    npm run check
    if ($LASTEXITCODE) { throw 'Mobile TypeScript check failed' }
    Set-Location android
    .\gradlew.bat :app:testDebugUnitTest :app:assemblePreview --no-daemon --console=plain
    if ($LASTEXITCODE) { throw 'Android verification failed' }
    & "$env:ANDROID_HOME\build-tools\37.0.0\apksigner.bat" verify .\app\build\outputs\apk\preview\app-preview.apk
    if ($LASTEXITCODE) { throw 'APK verification failed' }
    & "$root\.venv\Scripts\python.exe" "$root\scripts\diagnostics\apk.py" $env:ANDROID_HOME .\app\build\outputs\apk\preview\app-preview.apk
    if ($LASTEXITCODE) { throw 'APK packaging checks failed' }
} finally {
    Pop-Location
    foreach ($key in $previous.Keys) { [Environment]::SetEnvironmentVariable($key,$previous[$key]) }
}
