"""Apodix v1 image pipeline, ported from the Kotlin app (OpenCV calls kept one to one).

    detect_document  scanner/DocumentDetector.kt     paper = largest bright, low-saturation blob
    warp_document    scanner/PerspectiveCorrector.kt flatten the detected quad
    clean_scan       scanner/DocumentScanner.kt      upscale to 1600 px, Sauvola binarisation,
                                                     everything outside the paper forced white

In the app the user could adjust the detected corners before the warp; here the
automatic detection is used as is, and when it is not reliable the whole image is
kept, which is what the app showed by default.
"""

from __future__ import annotations

import cv2
import numpy as np


def largest_paper_contour(bgr: np.ndarray, sat_max: float) -> np.ndarray | None:
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    _, s, v = cv2.split(hsv)
    v_blur = cv2.GaussianBlur(v, (7, 7), 0)
    _, v_th = cv2.threshold(v_blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, s_th = cv2.threshold(s, sat_max, 255, cv2.THRESH_BINARY_INV)
    mask = cv2.bitwise_and(v_th, s_th)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    return max(contours, key=cv2.contourArea)


def sort_points(points: np.ndarray) -> np.ndarray:
    """Top-left, top-right, bottom-right, bottom-left (same rule as the Kotlin code)."""
    pts = [tuple(p) for p in points]
    by_sum = sorted(pts, key=lambda p: p[0] + p[1])
    by_diff = sorted(pts, key=lambda p: p[1] - p[0])
    return np.float32([by_sum[0], by_diff[0], by_sum[-1], by_diff[-1]])


def detect_document(bgr: np.ndarray) -> np.ndarray | None:
    h, w = bgr.shape[:2]
    ratio = 1000.0 / max(h, w) if max(h, w) > 1000 else 1.0
    small = cv2.resize(bgr, (int(w * ratio), int(h * ratio))) if ratio != 1.0 else bgr
    frame_area = float(small.shape[0] * small.shape[1])
    contour = largest_paper_contour(small, sat_max=70.0)
    if contour is None or cv2.contourArea(contour) < frame_area * 0.05:
        return None
    box = cv2.boxPoints(cv2.minAreaRect(contour.astype(np.float32))) / ratio
    return sort_points(box)


def is_reliable(points: np.ndarray | None, shape: tuple[int, ...]) -> bool:
    if points is None or len(points) != 4:
        return False
    x, y = points[:, 0], points[:, 1]
    area = abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))) / 2
    frame = float(shape[0] * shape[1])
    return frame * 0.05 <= area <= frame * 0.99


def warp_document(bgr: np.ndarray, points: np.ndarray) -> np.ndarray:
    tl, tr, br, bl = points
    width = int(max(np.hypot(*(br - bl)), np.hypot(*(tr - tl))))
    height = int(max(np.hypot(*(tr - br)), np.hypot(*(tl - bl))))
    dst = np.float32([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]])
    matrix = cv2.getPerspectiveTransform(np.float32(points), dst)
    return cv2.warpPerspective(bgr, matrix, (width, height))


def sauvola(gray: np.ndarray, window: int, k: float, r: float = 128.0) -> np.ndarray:
    g = gray.astype(np.float32)
    mean = cv2.boxFilter(g, cv2.CV_32F, (window, window))
    sq_mean = cv2.boxFilter(g * g, cv2.CV_32F, (window, window))
    std = np.sqrt(np.maximum(sq_mean - mean * mean, 0))
    threshold = mean * (1 + k * (std / r - 1))
    return np.where(g > threshold, 255, 0).astype(np.uint8)


def clean_scan(bgr: np.ndarray) -> np.ndarray:
    if bgr.shape[1] < 1600:
        r = 1600.0 / bgr.shape[1]
        bgr = cv2.resize(bgr, (1600, int(bgr.shape[0] * r)), interpolation=cv2.INTER_CUBIC)
    contour = largest_paper_contour(bgr, sat_max=80.0)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    binary = sauvola(gray, window=41, k=0.3)
    if contour is not None:
        mask = np.zeros(gray.shape, np.uint8)
        cv2.drawContours(mask, [contour], -1, 255, -1)
        eroded = cv2.erode(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        binary[eroded == 0] = 255
    return binary


def scan(image: bytes) -> tuple[np.ndarray, dict]:
    """Full v1 capture pipeline: detect -> warp (if reliable) -> clean scan. Returns the binary image."""
    bgr = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError("could not decode image")
    points = detect_document(bgr)
    reliable = is_reliable(points, bgr.shape)
    doc = warp_document(bgr, points) if reliable and points is not None else bgr
    return clean_scan(doc), {"document_detected": reliable}
