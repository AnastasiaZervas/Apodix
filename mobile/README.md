# Apodix mobile app

Expo / React Native, TypeScript. Photograph a receipt, see what was read and how sure the checks are
(green: every check passed; orange: a field to look at, with the reasons), correct, approve, keep.
All reading happens on the server (`backend/app/api`); the phone only takes the photo and shows the
result.

```
 Phone (this app)                         Server (your machine)
 camera / gallery ── photo ──WireGuard──► API ─► OCR ─► text model ─► checks ─► SQLite
 fields + confidence ◄──────── JSON ─────┘
```

## Connection and security

- The phone reaches the API **only through WireGuard**: the server listens on its WireGuard address,
  not on the local network or the internet. Every request carries the API token, kept in the phone's
  secure storage (Android Keystore).
- Inside the tunnel the API speaks plain HTTP, so the release build allows cleartext traffic
  (`expo-build-properties`, `usesCleartextTraffic`). WireGuard already encrypts the traffic; TLS on the
  API would add a second layer and is the step before exposing it any other way.
- The app asks for the camera only (photo library access when you pick a photo); location and
  microphone permissions are blocked.
- Photos are shrunk on the phone to 2,400 px on the long side and re-encoded as JPEG before they are
  sent (`src/photo.ts`): a few hundred KB instead of several MB through the tunnel, and the camera's
  EXIF (location, device) stays behind. The server applies the same limit and strips metadata again,
  whatever arrives. To check on the first device test: a photo taken in portrait arrives upright.

## Build (no Expo account, no cloud: everything on your machine)

Prerequisites, already on this machine: Node 22, Java 17, the Android SDK (`~/Android/Sdk`).

```bash
cd mobile
npm install
export ANDROID_HOME=$HOME/Android/Sdk

# Development build: one APK, then code changes appear on the phone in about a second.
npx expo prebuild --platform android
npx expo run:android            # phone connected over USB with USB debugging on
npx expo start --dev-client     # afterwards: live reload while editing

# Release APK, signed with your own key (keep the keystore out of git).
cd android && ./gradlew assembleRelease
# -> android/app/build/outputs/apk/release/app-release.apk
```

Checks without a phone: `npm run typecheck` (TypeScript, strict).

## Dependencies

Expo SDK 58 (React Native 0.88, React 19.3), scaffolded with `create-expo-app --template
blank-typescript`; every native module added with `npx expo install` so its version matches the SDK.
`react-native-safe-area-context` replaces React Native's own `SafeAreaView`, which is deprecated and
does nothing on Android.

`npm audit` reports advisories in two packages, `plist` and `minimatch`. Both come in through Expo's
own build tooling (`@expo/config-plugins` → `xcode` → `plist`, which parses iOS property lists, and
`@expo/fingerprint` → `minimatch`) and run only on the build machine, on our own project files; neither
is part of the app on the phone. Forcing them to new major versions under Expo would risk the build,
so they stay until an Expo release updates them.

## Screens

| Screen | What it does |
|---|---|
| Connection | Server address (WireGuard) and token; *Check* calls `/health` and lists receipts to test the token |
| Receipts | Newest first, with total and status; *Photo* or *From gallery* reads a new one |
| Receipt | Status banner and warnings, the photo, every field with its confidence (tap for the reasons), edit, save, approve, delete |
