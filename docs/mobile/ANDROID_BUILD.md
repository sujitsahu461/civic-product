# CivicSetu Android build

## Current configuration

- Expo SDK 58 and React Native 0.88.1.
- Android application ID: `com.civicsetu.mobile`.
- Version: `0.1.0`.
- API URL: `EXPO_PUBLIC_CIVICSETU_API_URL`.
- The app requests camera, microphone and foreground location access for optional report evidence. See `frontend/mobile/app.json` for plugin settings.

## Checks completed

`npx expo install --check` and `npx expo export --platform android` have passed. The export is a JavaScript bundle, not an installable APK.

## Local development

```powershell
cd frontend/mobile
$env:EXPO_PUBLIC_CIVICSETU_API_URL="http://10.0.2.2:8000"
npm ci
npm run android
```

For a physical Android device, use the development computer's reachable LAN IP instead of `10.0.2.2`. For hosted use, configure the HTTPS Django URL. Never commit a secret or machine-specific production URL.

## Local emulator build on Windows

Start Django on port 8000 and boot one x86_64 emulator. Use a short physical checkout path such as `C:\src\civic`. Node can expand mapped drives to their longer original paths. The project uses Android SDK 37, Build Tools 37.0.0, CMake 3.22.1 and NDK 27.1.12297006. Gradle needs a Java 17 toolchain for the React Native plugins. Put Android SDK platform-tools on PATH.

To build separately after Expo has generated the Android project, run these commands from `frontend/mobile` in PowerShell.

```powershell
if (!(Test-Path android/gradlew.bat)) { npx expo prebuild --platform android }
# Ask CMake to shorten generated object paths before Ninja reaches the Windows limit.
# Expo can regenerate android/, so repeat this step after a clean prebuild.
'set(CMAKE_OBJECT_PATH_MAX 240)' | Set-Content android/app/short-paths.cmake -Encoding ascii
if (!(Select-String -Quiet -SimpleMatch 'short-paths.cmake' android/app/build.gradle)) {
    @'

android.defaultConfig.externalNativeBuild.cmake.arguments "-DCMAKE_PROJECT_INCLUDE=" + file("short-paths.cmake").absolutePath.replace('\\', '/')
'@ | Add-Content android/app/build.gradle -Encoding ascii
}
Push-Location android
try {
    .\gradlew.bat :app:assembleDebug -PreactNativeArchitectures=x86_64 --max-workers=2
    if ($LASTEXITCODE) { throw "Android build failed" }
} finally { Pop-Location }
adb -e install -r android/app/build/outputs/apk/debug/app-debug.apk
adb -e reverse tcp:8081 tcp:8081
$env:EXPO_PUBLIC_CIVICSETU_API_URL="http://10.0.2.2:8000"
npx expo start --localhost --port 8081
```

Keep Metro running and open CivicSetu on the emulator. The debug APK needs Metro. The x86_64 build targets the emulator and does not include ARM binaries.

## EAS build

Use `phone` for a standalone APK on an Android phone. Use `production` for the Play Store bundle. Both profiles use the EAS production environment. Set the public variable `EXPO_PUBLIC_CIVICSETU_API_URL` there to the deployed HTTPS base address. The app adds `/api/v1`. Check that the backend serves the expected JSON at `/api/v1/auth/captcha/` before building. The `preview` profile is separate and allows a local API for development.

From the repository root, with EAS authenticated and signing configured, run the following.

```powershell
cd frontend/mobile
npx eas-cli build --platform android --profile phone
```

Install the resulting APK directly on Android. Expo Go and Metro are unnecessary for this build. Android requires the same signing key to update an existing installation with the same package name. Preserve the previous installation and its data if signing keys differ. Never put signing credentials in source files.

## APK status

On 16 December 2026, the local x86_64 debug APK passed Android signature verification and installed on an Android 8.0 (API 26) emulator. With Metro and an isolated Django database running, guest tracking displayed a synthetic complaint, its pending status and the creation event. The tracking and timeline requests both returned HTTP 200.

This check did not cover ARM devices, release signing, EAS authentication, camera capture, microphone recording, GPS or offline synchronization.
