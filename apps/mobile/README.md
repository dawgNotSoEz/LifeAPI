# LifeAPI Mobile

The React Native UI calls the Kotlin module in android/app/src/main/java/com/lifeapi. The app starts paused. It reads Usage Events only after both Usage Access and Start tracking. Optional Accessibility access enables per-minute scroll counts. It does not request notification content, screenshots, contacts or root access.

For the signed Windows-to-phone installation path see [Monitoring](../../MONITORING.md).

## Building on Windows

Use Node 24, a JDK compatible with Gradle 9.4.1 and Android command line tools. Install platform-tools, platforms;android-37.0, build-tools;37.0.0, build-tools;36.0.0, ndk;28.2.13676358 and cmake;3.22.1. Set ANDROID_HOME or use the project-local .tools/android directory. Run scripts/development/android.ps1 from the repository root. The script checks TypeScript, runs JUnit, builds an ARM64 preview with bundled JS and verifies its signature. The preview package com.lifeapi.preview uses debug signing. It is intended for personal testing only.

Release signing is separate. Set LIFEAPI_KEYSTORE, LIFEAPI_STORE_PASSWORD, LIFEAPI_KEY_ALIAS and LIFEAPI_KEY_PASSWORD privately in the build environment before assembleRelease. Keep the signing key out of Git. Release signing and updates require verification in M10.

## Operation and privacy

Open Usage Access settings, enable the app and return. Before starting, optionally enter excluded package IDs. Pause to change exclusions. Pausing discards the current unfinished interval and skips history while paused. WorkManager schedules collection at 15-minute intervals subject to Android constraints. Refresh summary also reconciles activity locally. Closed app intervals, screen state, gap indicators and stable identifiers remain in Room. The daily summary clips intervals at local midnight. A gap is recorded when history is unavailable or exceeds a 24-hour query window.

Pair only with the owner's trusted HTTPS API base ending in /api/v1. Device credentials are encrypted with an Android Keystore key. The server must present a certificate trusted by the phone. Loopback on the phone does not refer to the PC. Network failure leaves events pending. Use Sync now, then refresh the summary. Rotation invalidates the old credential.

## Deferred device verification

1. Confirm the unpaired app remains paused before consent. Start with one excluded package.
2. Switch between allowed and excluded apps, lock and unlock, refresh and compare intervals with the clock.
3. Stay offline through app process recreation. Verify the queue remains and the excluded app is absent.
4. Reconnect and pair. Verify the device status, queue drain, interval durations and replay protection on the backend.
5. Revoke Usage Access. Check that collection stops and a gap is visible. Verify reboot behavior, battery impact and Samsung background restrictions before release.

The template is adapted from @react-native-community/template 0.89.0 under TEMPLATE-LICENSE.
