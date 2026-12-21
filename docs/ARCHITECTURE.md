# Architecture

This document explains how Apodix turns a photo of a receipt into structured, searchable data.
It is written for developers who want to understand or extend the code.

## Layers

| Layer | Packages | Responsibility |
|---|---|---|
| UI | `ui/*`, `theme/` | Jetpack Compose screens and Material 3 theme. Each screen has a Hilt `ViewModel` exposing `StateFlow`s. |
| Domain | `scanner/`, `ocr/`, `pdf/`, `domain/model/` | Image processing, OCR, parsing and PDF generation. These are plain Kotlin objects and classes with no Compose dependencies. |
| Data | `data/db`, `data/repository`, `di/` | Room database, DAO, repository and Hilt wiring. |

Navigation is defined in [`ui/navigation/AppNavigation.kt`](../app/src/main/java/com/apodix/scanner/ui/navigation/AppNavigation.kt):
**Splash → Library ⇄ Expenses** (bottom bar), **Library → Camera → (Crop, optional) → Preview → save → Library**, and **Library → Detail**.

## 1. Document detection: `scanner/DocumentDetector.kt`

Classic Canny + contour approaches often lock onto the largest rectangle in the frame, which is usually the table and not the receipt.
Apodix uses a property that holds for almost every receipt instead: **the paper is the brightest, least-saturated region in the image.**

1. Downscale so the long side is at most 1000 px, which gives speed and stable thresholds.
2. Convert to HSV.
3. Build a mask that is **V > Otsu(V)** AND **S ≤ 70**. This keeps bright paper and rejects skin, fingers and colored surfaces.
4. Run a morphological close and then an open (25 px ellipse) to fill text holes and remove specks.
5. Take the largest external contour, then `minAreaRect`, then 4 corners ordered TL, TR, BR, BL.
6. Reject the result if the region covers less than 5% of the frame or nearly all of it.

## 2. Perspective correction: `scanner/PerspectiveCorrector.kt`

Output size comes from the longest opposing edges of the quad.
`getPerspectiveTransform` + `warpPerspective` then produce a flat, top-down image of the receipt.

## 3. Clean scan: `scanner/DocumentScanner.cleanScan`

1. **Upscale** to at least 1600 px wide (bicubic) to give the OCR engine enough detail.
2. **Re-compute the paper mask** on the warped crop, which makes it robust to loose crops, and erode it slightly.
3. **Sauvola binarization**: `T = m · (1 + k · (σ / R − 1))` with window 41, k = 0.3, R = 128.
   The local mean `m` and standard deviation `σ` come from box filters, so the cost is O(1) per pixel regardless of window size.
   Sauvola handles the uneven lighting and faded print of thermal receipts much better than a global or Gaussian threshold.
4. Force everything outside the paper mask to white.

Each stage fails softly. If a step throws an exception or can't improve the image, the previous result is used, so the user always gets a usable document.

The preview screen also offers **Original**, **Black & White** (Gaussian adaptive threshold) and **Bright** (CLAHE on luminance) filters through `ImageEnhancer`.

## 4. OCR: `ocr/TesseractManager.kt`

- The `ell` and `eng` traineddata files ship in `assets/tessdata/`. They are copied to internal storage on first run and again when `TESSDATA_VERSION` is bumped.
- The engine runs Tesseract with the LSTM-only engine, `PSM_AUTO`, preserved inter-word spaces and a 300 DPI hint.
- It works fully offline and needs no Google Play Services.

## 5. Parsing: `ocr/ReceiptParser.kt`

OCR output from receipts is noisy, so the parser uses defensive heuristics:

| Field | Strategy |
|---|---|
| **Total** | Find lines containing total keywords (`ΣΥΝΟΛΟ`, `ΠΛΗΡΩΤΕΟ`, `TOTAL`…), also checking the following line, and take the largest value. Common misreads such as `ΣΥΜ0Λ0` are normalized first. If no keyword matches, fall back to the largest plausible decimal. Values inside dates, phone numbers, ΑΦΜ or ΓΕΜΗ lines are rejected. |
| **Store** | First the [Greek brand database](../app/src/main/java/com/apodix/scanner/domain/model/GreekBrandDatabase.kt) (~400 keywords, longest match wins), then a legacy map, then the most "name-like" line in the header. |
| **Category** | The category of the matched brand, otherwise keyword classification in a fixed priority order (specific categories before generic ones). |
| **Date** | Numeric (`dd/mm/yy[yy]`) or month-name formats, checked for valid ranges and stored as epoch millis at noon. Expenses are grouped by purchase date, not scan date. |
| **VAT** | Amount found on `ΦΠΑ` / `VAT` lines. |
| **Payment** | Card brand (Visa, Mastercard…), debit or credit, contactless, cash, IRIS or PayPal. |
| **Items** | Lines that end in a price and contain no total, payment or metadata keywords. Quantities come from `N x price` on the same line or the line above. A4 invoices are detected by their per-line VAT-rate column and parsed separately. |

**Text normalization** is the key to matching. Text is uppercased, Greek accents are stripped and **Latin look-alike letters are folded to Greek** (`A→Α`, `P→Ρ`, `H→Η`…), because Tesseract often mixes the two scripts within one word.
Short keywords (fewer than 5 characters, e.g. `ΑΒ`, `BP`) must match a whole word, so they don't produce false positives inside codes or hashes.

## 6. PDF: `pdf/PdfGenerator.kt`

Each receipt becomes a single-page PDF whose page has the receipt's own aspect ratio, edge to edge with no margins.
The long side is capped at 2200 px to keep files small.
Files are written to app-specific external storage (`Android/data/com.apodix.scanner/files/Receipts`) and shared through a `FileProvider`.

## 7. Data model

`ReceiptEntity` (Room, table `receipts`):

| Column | Notes |
|---|---|
| `id` | auto-generated primary key |
| `imagePath`, `thumbnailPath`, `pdfPath` | files in app storage |
| `ocrText` | raw OCR output (searchable) |
| `description`, `amount`, `category` | editable by the user before saving |
| `createdAt` | scan time |
| `transactionDate` | purchase date parsed from the receipt (falls back to `createdAt`) |
| `storeName`, `paymentMethod`, `vat` | structured fields, parsed once at save time |
| `itemsJson` | serialized line items (`name|price|qty|unit;…`; the legacy `name:price` format is still read) |

Schema changes use explicit `Migration`s. For example, `MIGRATION_2_3` adds the structured fields and backfills `transactionDate` from `createdAt`, so existing receipts keep their month grouping.

## Testing

`app/src/test/` contains JVM unit tests for `ReceiptParser`, `ReceiptCategory` and `GreekBrandDatabase`.
Run them with:

```bash
./gradlew testDebugUnitTest
```
