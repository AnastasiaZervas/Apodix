<div align="center">

<img src="design_assets/apodix_app_icon.png" alt="Apodix logo" width="120" />

# Apodix

**An offline, privacy-first receipt scanner and expense tracker for Android, built for Greek receipts.**

Point your camera at a receipt. Apodix finds the paper, flattens it and turns it into a clean PDF.
It also reads the text on-device to fill in the store, total, date, VAT, payment method and line items.

[![Android CI](https://github.com/AnastasiaZervas/Apodix/actions/workflows/android-v1.yml/badge.svg)](https://github.com/AnastasiaZervas/Apodix/actions/workflows/android-v1.yml)
![Platform](https://img.shields.io/badge/platform-Android%208.0%2B-3DDC84?logo=android&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-2.3-7F52FF?logo=kotlin&logoColor=white)
![Jetpack Compose](https://img.shields.io/badge/UI-Jetpack%20Compose-4285F4?logo=jetpackcompose&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../LICENSE)

[Features](#features) · [Tech stack](#tech-stack) · [Architecture](#architecture) · [Getting started](#getting-started) · [User manual (Greek)](docs/USER_MANUAL.el.md)

</div>

> [!NOTE]
> This is **Apodix v1**, the original on-device Android app. It is kept here unchanged as the reference
> point for **Apodix v2**, the self-hosted AI rebuild. See the [main README](../README.md).

---

## Why Apodix?

Most receipt apps send your data to the cloud, need Google Play Services or don't understand Greek receipts.
Apodix was built around three constraints:

- **On-device processing.** Image processing, OCR, PDF generation and storage all run locally. No account, no ads and no analytics.
- **Works without Google Play Services.** It runs on de-Googled ROMs such as LineageOS because it uses CameraX, OpenCV and Tesseract, and not ML Kit.
- **Made for Greek receipts and everyday users.** The UI is fully in Greek with large type and simple flows. The parsing is tuned for Greek receipts: accents, Greek/Latin look-alike letters, and keywords such as `ΣΥΝΟΛΟ`, `ΦΠΑ` and `ΑΦΜ`.

## Features

| | |
|---|---|
| 📷 **Smart capture** | A CameraX viewfinder with automatic document detection, or import from the gallery. |
| ✂️ **Auto crop & deskew** | OpenCV finds the receipt and corrects perspective, and you can adjust the four corners by hand. |
| 🧼 **Scanner-quality output** | Sauvola adaptive binarization and background removal give a crisp black-and-white page. |
| 🔤 **Offline OCR** | Tesseract (LSTM) with Greek + English language data bundled in the APK. |
| 🧠 **Receipt understanding** | Extracts total, store, category, transaction date, VAT, payment method (card brand, debit/credit, contactless) and line items with quantities. |
| 🏪 **~300 Greek brands** | Built-in brand database (≈400 keywords) with 139 bundled logos for instant, offline recognition. |
| 🗂️ **18 categories** | Automatic categorization (supermarket, pharmacy, fuel, café, bills…) with manual override. |
| 📄 **PDF export & sharing** | One edge-to-edge PDF per receipt, shared through Viber, WhatsApp, Telegram, e-mail and other apps. |
| 📊 **Monthly expenses** | Animated pie chart, per-category breakdown, month-over-month comparison and most-bought products. |
| 🔍 **Library & search** | Search by store, description, category or OCR text, and filter by category. |

## Tech stack

| Area | Technology |
|---|---|
| Language | Kotlin (JVM 17) |
| UI | Jetpack Compose · Material 3 |
| Architecture | MVVM · unidirectional state with `StateFlow` |
| Dependency injection | Hilt |
| Persistence | Room (SQLite) with explicit schema migrations |
| Camera | CameraX |
| Computer vision | OpenCV 4.9 |
| OCR | Tesseract 5 via [Tesseract4Android](https://github.com/adaptech-cz/Tesseract4Android) (`ell` + `eng`) |
| PDF | Android `PdfDocument` API (no third-party dependency) |
| Images | Coil |
| Navigation | Navigation Compose |
| Build | Gradle (Kotlin DSL) · version catalog · GitHub Actions CI |

**Min SDK** 26 (Android 8.0) · **Target / Compile SDK** 36

## Architecture

```mermaid
flowchart LR
    A[Camera / Gallery] --> B[DocumentDetector<br/>HSV paper mask + minAreaRect]
    B --> C[Crop screen<br/>adjustable corners]
    C --> D[PerspectiveCorrector<br/>4-point warp]
    D --> E[DocumentScanner.cleanScan<br/>upscale · paper mask · Sauvola]
    E --> F[TesseractManager<br/>ell+eng LSTM OCR]
    F --> G[ReceiptParser<br/>amount · store · date · VAT · items]
    G --> H[(Room DB)]
    E --> I[PdfGenerator]
    I --> H
    H --> J[Library · Detail · Expenses]
```

The app follows a layered MVVM structure:

- **UI (`ui/`)**: Compose screens, each paired with a Hilt `ViewModel` that exposes `StateFlow` state.
- **Domain (`domain/`, `ocr/`, `scanner/`, `pdf/`)**: pure image-processing and parsing logic with no UI dependencies, so it is easy to unit-test.
- **Data (`data/`)**: Room entities, DAO and a repository that exposes `Flow`s to the UI.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details on the vision pipeline, the OCR heuristics and the data model.

### Project structure

```
app/src/main/java/com/apodix/scanner/
├── data/            # Room database, entity, DAO, repository
├── di/              # Hilt modules (database, migrations)
├── domain/model/    # Categories, Greek brand database, logo & product-icon mapping
├── ocr/             # Tesseract wrapper + receipt text parser
├── pdf/             # PDF generation
├── scanner/         # OpenCV document detection, perspective correction, enhancement
├── theme/           # Material 3 colors, typography, theme
└── ui/              # Compose screens: camera, crop, preview, library, detail, expenses
```

## Getting started

### Prerequisites

- **Android Studio**, a recent stable release that supports Android Gradle Plugin 9
- **JDK 17** (bundled with Android Studio)
- **Android SDK 36**
- An Android device or emulator running **Android 8.0 (API 26)** or newer. A real device with a camera is recommended.

### Build & run

```bash
git clone https://github.com/AnastasiaZervas/Apodix.git
cd Apodix/v1-android
```

**With Android Studio:** choose *File → Open*, select the `v1-android/` folder, wait for Gradle sync, then press **Run ▶**.

**From the command line:**

```bash
# Build a debug APK
./gradlew assembleDebug

# Install it on a connected device (USB debugging enabled)
./gradlew installDebug
# or: adb install app/build/outputs/apk/debug/app-debug.apk
```

> The Tesseract language files (`ell.traineddata`, `eng.traineddata`) are bundled in `app/src/main/assets/tessdata/`, so no extra download is needed.

### Run the tests

```bash
./gradlew testDebugUnitTest
```

The unit tests cover the receipt parser and the categorization logic. Examples include totals printed under the keyword, OCR misreads such as `ΣΥΜ0Λ0`, dates, VAT, payment methods, line items with quantities, item serialization and brand matching.

### Install a prebuilt APK

Every push to `main` that changes `v1-android/` builds a debug APK in CI. Open the latest [Android CI run](https://github.com/AnastasiaZervas/Apodix/actions/workflows/android-v1.yml) and download the **`apodix-debug-apk`** artifact. To install it on a phone, allow *Install unknown apps* for your browser or file manager.

## Using the app

1. Tap **ΣΑΡΩΣΗ** and point the camera at the receipt.
2. Check the detected corners, then tap **ΕΠΙΒΕΒΑΙΩΣΗ**.
3. Review the detected store, amount and category, and edit them if needed.
4. Tap **ΑΠΟΘΗΚΕΥΣΗ** to save, or **ΚΟΙΝΟΠΟΙΗΣΗ** to send the PDF.
5. Open **Τα Έξοδά μου** for the monthly breakdown.

📘 The full step-by-step guide for end users, in Greek, is in **[docs/USER_MANUAL.el.md](docs/USER_MANUAL.el.md)**.

## Privacy & permissions

| Permission | Why |
|---|---|
| `CAMERA` | Capturing receipts |
| `INTERNET`, `ACCESS_NETWORK_STATE` | Only for showing logos of stores that don't have a bundled logo (see below) |
| `VIBRATE` | Haptic feedback |
| `READ/WRITE_EXTERNAL_STORAGE` | Legacy file access on Android 9 and older only (`maxSdkVersion=28`) |

- Receipt images, OCR text, PDFs and the database stay on the device. Nothing is uploaded.
- For a recognized brand without a bundled logo, the app requests that store's icon from Google's public favicon service. The request contains only the store's domain (e.g. `zara.com`) and none of the receipt's contents. When the device is offline, the category icon is shown instead.
- In release builds, the recognized receipt text is not written to the system log.

## Roadmap

- [ ] Multi-page documents (several receipts or pages in one PDF)
- [ ] CSV / Excel export of expenses
- [ ] Optional, encrypted local backup & restore
- [ ] Tablet / landscape layouts
- [ ] Instrumented UI tests for the main flows

## License

Released under the [MIT License](../LICENSE).

**Third-party components:**
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) and the [tessdata](https://github.com/tesseract-ocr/tessdata) language files (Apache 2.0)
- [Tesseract4Android](https://github.com/adaptech-cz/Tesseract4Android) (Apache 2.0)
- [OpenCV](https://opencv.org/) (Apache 2.0)

**Trademarks:** store names and logos bundled in `res/drawable/brand_*.png` belong to their respective owners. They appear only so users can recognize where a receipt comes from, and do not imply any affiliation with or endorsement by those companies.

---

<div align="center">
Designed & developed by <a href="https://github.com/AnastasiaZervas">Anastasia Zervas</a>
</div>
