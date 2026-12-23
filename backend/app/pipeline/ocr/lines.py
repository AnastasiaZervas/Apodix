"""Cut a receipt photo into text lines, for OCR engines that read one line at a time.

Receipts are a single column of text, so classic projection-profile segmentation is
enough and needs no model:

1. flatten the paper: v1's paper detection and perspective warp, used only when the
   detection is reliable (EXP-000 showed the warp helps on photos; v1's binarisation
   is what hurt, and it is not used here);
2. even out the lighting: divide by a blurred background estimate, so faded thermal
   ink and shadows become uniform dark-on-white;
3. ink mask with Otsu's threshold, without specks and without dark regions touching
   the image border (table, shadows, warp corners);
4. deskew: try small angles and keep the one whose row profile is sharpest;
5. runs of inked rows are lines; runs much taller than the median are split at
   their faintest row (touching lines), much shorter runs are dropped (specks).

Limits, by design: skew beyond ±6° and multi-column layouts are not handled. Both are
rare on receipts; the OCR evaluation on GR-Synth measures what they cost.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from app.pipeline.strategies.regex_v1.scan import detect_document, is_reliable, warp_document


@dataclass(frozen=True)
class LineBox:
    x0: int
    y0: int
    x1: int
    y1: int

    @property
    def height(self) -> int:
        return self.y1 - self.y0


MAX_PIXELS = 4_000_000  # the segmenter's memory grows with the pixel count: 1 MP ~90 MB, 12 MP over 3 GB


def decode_gray(image: bytes, *, flatten: bool = True, max_pixels: int = MAX_PIXELS) -> tuple[np.ndarray, dict]:
    """Image bytes -> grayscale page, warped flat when the paper is found reliably, at most `max_pixels`.

    A 12-megapixel phone photo (CORD) took the segmenter past 3 GB and, with the recogniser on top,
    the evaluation was killed for running out of memory. A larger image is scaled down first: a receipt
    photographed at 4 MP still prints its text far larger than the 48-pixel line the recogniser reads."""
    bgr = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError("could not decode image")
    info: dict = {"warped": False, "scale": 1.0}
    pixels = bgr.shape[0] * bgr.shape[1]
    if pixels > max_pixels:
        f = (max_pixels / pixels) ** 0.5
        bgr = cv2.resize(bgr, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        info["scale"] = round(f, 3)
    if flatten:
        points = detect_document(bgr)
        if is_reliable(points, bgr.shape) and points is not None:
            bgr = warp_document(bgr, points)
            info["warped"] = True
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), info


def normalize_background(gray: np.ndarray) -> np.ndarray:
    """Divide by the background (a large median blur), so ink contrast is uniform across the page."""
    k = max(15, (min(gray.shape) // 20) | 1)  # odd, about 5 % of the short side
    background = cv2.medianBlur(gray, k)
    return cv2.divide(gray, background, scale=255)


def ink_mask(gray: np.ndarray) -> np.ndarray:
    flat = normalize_background(gray)
    blur = cv2.GaussianBlur(flat, (3, 3), 0)
    _, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    return clean_mask(mask)


def clean_mask(mask: np.ndarray) -> np.ndarray:
    """Drop specks (tiny components) and large dark regions that touch the border."""
    h, w = mask.shape
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    keep = np.zeros(n, bool)
    min_area = max(3, int(h * w * 2e-6))
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        touches = x == 0 or y == 0 or x + bw == w or y + bh == h
        if area < min_area or (touches and (bw > 0.2 * w or bh > 0.05 * h)):
            continue
        keep[i] = True
    return np.where(keep[labels], 255, 0).astype(np.uint8)


def _sharpness(mask: np.ndarray) -> float:
    """How line-like the row profile is: text rows alternate with blank rows when the page is straight."""
    profile = mask.sum(axis=1, dtype=np.float64)
    return float(np.square(np.diff(profile)).sum())


def estimate_skew(mask: np.ndarray, max_deg: float = 6.0, step: float = 0.25) -> float:
    """Angle (degrees) that makes text lines horizontal, by maximising row-profile sharpness."""
    scale = min(1.0, 600 / max(mask.shape))
    small = cv2.resize(mask, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else mask
    h, w = small.shape
    centre = (w / 2, h / 2)
    best, best_angle = -1.0, 0.0
    for angle in np.arange(-max_deg, max_deg + 1e-9, step):
        m = cv2.getRotationMatrix2D(centre, float(angle), 1.0)
        rotated = cv2.warpAffine(small, m, (w, h), flags=cv2.INTER_NEAREST, borderValue=0)
        score = _sharpness(rotated)
        if score > best:
            best, best_angle = score, float(angle)
    return best_angle


def rotate(img: np.ndarray, angle: float, border: int) -> np.ndarray:
    if abs(angle) < 1e-6:
        return img
    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderValue=border)


def _runs(active: np.ndarray) -> list[tuple[int, int]]:
    """[start, end) of each run of True values."""
    padded = np.concatenate([[False], active, [False]]).astype(np.int8)
    edges = np.flatnonzero(np.diff(padded))
    return list(zip(edges[::2].tolist(), edges[1::2].tolist(), strict=True))


def _split_tall(run: tuple[int, int], profile: np.ndarray, typical: float) -> list[tuple[int, int]]:
    start, end = run
    if end - start <= 1.8 * typical:
        return [run]
    # Cut at the faintest row away from the edges, then try again on each half.
    lo, hi = start + int(0.5 * typical), end - int(0.5 * typical)
    if hi <= lo:
        return [run]
    cut = lo + int(np.argmin(profile[lo:hi]))
    return _split_tall((start, cut), profile, typical) + _split_tall((cut, end), profile, typical)


def blank_qr_codes(gray: np.ndarray) -> tuple[np.ndarray, int]:
    """Paint QR codes (the myDATA code at the bottom) white: they are not text and confuse line OCR."""
    found, points = cv2.QRCodeDetector().detectMulti(gray)
    rects = [cv2.boundingRect(q.astype(np.int32)) for q in points] if found and points is not None else []
    if not rects:
        # Blurred codes the detector cannot decode. The lighting-corrected mask works on photos; a plain
        # Otsu mask catches large codes that background division flattens into "background".
        _, plain = cv2.threshold(cv2.GaussianBlur(gray, (3, 3), 0), 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        rects = _dense_squares(ink_mask(gray)) or _dense_squares(plain)
    out = gray.copy()
    white = int(np.percentile(gray, 95))
    for x, y, w, h in rects:
        m = max(4, w // 8)  # quiet zone
        out[max(0, y - m):y + h + m, max(0, x - m):x + w + m] = white
    return out, len(rects)


def _dense_squares(mask: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Square, densely inked blobs much taller than a text line: what a QR code looks like."""
    h, w = mask.shape
    k = max(3, w // 60)
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (k, k)))
    n, _, stats, _ = cv2.connectedComponentsWithStats(closed)
    # A code can fall apart into a few blobs; merge blobs whose boxes touch (with a k margin).
    rects = _merge_touching([tuple(int(v) for v in stats[i][:4]) for i in range(1, n)], margin=k)
    out = []
    for x, y, bw, bh in rects:
        if not (0.08 * w <= bw <= 0.6 * w and 0.75 <= bw / bh <= 1.33):
            continue
        density = float((mask[y:y + bh, x:x + bw] > 0).mean())
        if density > 0.3:
            out.append((x, y, bw, bh))
    return out


def _merge_touching(rects: list[tuple[int, int, int, int]], margin: int) -> list[tuple[int, int, int, int]]:
    rects = list(rects)
    merged = True
    while merged:
        merged = False
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                ax, ay, aw, ah = rects[i]
                bx, by, bw, bh = rects[j]
                if ax - margin <= bx + bw and bx - margin <= ax + aw and ay - margin <= by + bh \
                        and by - margin <= ay + ah:
                    x0, y0 = min(ax, bx), min(ay, by)
                    rects[i] = (x0, y0, max(ax + aw, bx + bw) - x0, max(ay + ah, by + bh) - y0)
                    rects.pop(j)
                    merged = True
                    break
            if merged:
                break
    return rects


def deskew(gray: np.ndarray) -> tuple[np.ndarray, float]:
    angle = estimate_skew(ink_mask(gray))
    return rotate(gray, angle, border=int(np.median(gray))), angle


def segment_lines(gray: np.ndarray, *, pad: int = 3) -> list[LineBox]:
    """Line boxes, top to bottom, on an already deskewed page."""
    mask = ink_mask(gray)
    h, w = mask.shape
    profile = (mask > 0).sum(axis=1).astype(np.float32)
    active = profile > max(2.0, 0.005 * w)
    runs = [r for r in _runs(active) if r[1] - r[0] >= 3]
    if not runs:
        return []
    typical = float(np.median([e - s for s, e in runs]))
    split = [piece for r in runs for piece in _split_tall(r, profile, typical)]
    boxes: list[LineBox] = []
    for s, e in split:
        if e - s < 0.35 * typical:
            continue  # specks, dotted rules
        cols = np.flatnonzero((mask[s:e] > 0).sum(axis=0))
        if cols.size == 0:
            continue
        boxes.append(LineBox(max(0, int(cols[0]) - pad), max(0, s - pad), min(w, int(cols[-1]) + 1 + pad),
                             min(h, e + pad)))
    return boxes


def page_lines(image: bytes) -> tuple[list[np.ndarray], dict]:
    """Everything a line OCR engine needs: decode, flatten, deskew, segment, crop."""
    gray, info = decode_gray(image)
    gray, angle = deskew(gray)
    gray, qr = blank_qr_codes(gray)
    boxes = segment_lines(gray)
    info |= {"skew_deg": angle, "qr_codes": qr, "lines": len(boxes)}
    return crop_lines(gray, boxes), info


def crop_lines(gray: np.ndarray, boxes: list[LineBox]) -> list[np.ndarray]:
    return [gray[b.y0:b.y1, b.x0:b.x1] for b in boxes]
