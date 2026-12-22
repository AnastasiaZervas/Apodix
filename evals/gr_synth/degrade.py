"""Controlled degradations: what happens to a receipt between the printer and a phone photo.

Severity 0 is a clean scan, 3 is a faded, creased receipt photographed at an
angle on a table. Every operation and its parameters are returned, so a result
can be broken down by what made it fail. Randomness comes only from the numpy
Generator passed in, so the same seed gives the same image.
"""

from __future__ import annotations

import cv2
import numpy as np

# severity -> parameters (each op draws its exact value within these bounds)
LEVELS: dict[int, dict[str, float]] = {
    0: {"fade": 1.00, "patchy": 0.0, "blur": 0.0, "noise": 0.0, "shadow": 0.00, "crease": 0, "rotate": 0.0,
        "perspective": 0.00, "background": 0, "jpeg": 95},
    1: {"fade": 0.85, "patchy": 0.0, "blur": 0.6, "noise": 4.0, "shadow": 0.10, "crease": 0, "rotate": 2.0,
        "perspective": 0.00, "background": 0, "jpeg": 85},
    2: {"fade": 0.65, "patchy": 0.3, "blur": 1.0, "noise": 8.0, "shadow": 0.25, "crease": 1, "rotate": 4.0,
        "perspective": 0.03, "background": 1, "jpeg": 70},
    3: {"fade": 0.50, "patchy": 0.5, "blur": 1.4, "noise": 12.0, "shadow": 0.35, "crease": 2, "rotate": 7.0,
        "perspective": 0.06, "background": 1, "jpeg": 55},
}


def _fade(img: np.ndarray, paper: int, strength: float, patchy: float, rng: np.random.Generator) -> np.ndarray:
    """Thermal fading: ink drifts towards the paper colour, unevenly when `patchy` > 0."""
    h, w = img.shape
    keep = np.full((h, w), strength, dtype=np.float32)
    if patchy:
        low = rng.uniform(1 - patchy, 1.0, size=(max(2, h // 120), max(2, w // 120))).astype(np.float32)
        keep *= cv2.resize(low, (w, h), interpolation=cv2.INTER_CUBIC).clip(0.2, 1.0)
    out = paper - (paper - img.astype(np.float32)) * keep
    return out.clip(0, 255)


def _shadow(img: np.ndarray, depth: float, rng: np.random.Generator) -> np.ndarray:
    """Uneven light: a linear gradient darkening one side by up to `depth`."""
    h, w = img.shape
    angle = rng.uniform(0, 2 * np.pi)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    proj = xx / w * np.cos(angle) + yy / h * np.sin(angle)
    proj = (proj - proj.min()) / max(float(np.ptp(proj)), 1e-6)
    return img * (1 - depth * proj)


def _crease(img: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, dict]:
    """A fold line across the receipt: a dark ridge with a lighter edge next to it."""
    h, w = img.shape
    y0 = rng.uniform(0.2, 0.8) * h
    tilt = rng.uniform(-0.08, 0.08) * h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = yy - (y0 + tilt * (xx / w - 0.5))
    ridge = np.exp(-(dist / 2.5) ** 2) * 45 - np.exp(-((dist - 6) / 4) ** 2) * 15
    return img - ridge, {"y": round(float(y0 / h), 3), "tilt": round(float(tilt / h), 3)}


def _background(rng: np.random.Generator, h: int, w: int) -> np.ndarray:
    """A plain table-like surface with low-frequency texture."""
    base = rng.uniform(70, 160)
    tex = rng.normal(0, 18, size=(max(2, h // 40), max(2, w // 40))).astype(np.float32)
    return (base + cv2.resize(tex, (w, h), interpolation=cv2.INTER_CUBIC)).clip(0, 255)


def degrade(clean: np.ndarray, paper: int, severity: int, rng: np.random.Generator) -> tuple[bytes, dict]:
    """Apply severity-level degradations; return JPEG bytes and the exact operations applied."""
    p = LEVELS[severity]
    ops: dict[str, object] = {"severity": severity}
    img = clean.astype(np.float32)

    if p["fade"] < 1:
        strength = float(rng.uniform(p["fade"], min(1.0, p["fade"] + 0.1)))
        img = _fade(img, paper, strength, p["patchy"], rng)
        ops["fade"] = round(strength, 3)
        if p["patchy"]:
            ops["patchy"] = p["patchy"]
    for _ in range(int(p["crease"])):
        img, info = _crease(img, rng)
        ops.setdefault("creases", []).append(info)  # type: ignore[union-attr]

    h, w = img.shape
    pad = round(max(h, w) * (0.12 if p["background"] else 0.03))
    if p["background"]:
        canvas = _background(rng, h + 2 * pad, w + 2 * pad)
        ops["background"] = True
    else:
        canvas = np.full((h + 2 * pad, w + 2 * pad), float(paper), dtype=np.float32)
    H, W = canvas.shape

    # Geometry: rotate and (for photos) a perspective tilt, receipt corners -> destination quad.
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    jitter = p["perspective"] * min(h, w)
    dst = src + np.float32([pad, pad]) + rng.uniform(-jitter, jitter, size=(4, 2)).astype(np.float32)
    angle = float(rng.uniform(-p["rotate"], p["rotate"])) if p["rotate"] else 0.0
    rot = cv2.getRotationMatrix2D((W / 2, H / 2), angle, 1.0)
    dst = cv2.transform(dst[None], rot)[0].astype(np.float32)
    matrix = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(img, matrix, (W, H), flags=cv2.INTER_LINEAR, borderValue=float(paper))
    mask = cv2.warpPerspective(np.ones_like(img), matrix, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    img = warped * mask + canvas * (1 - mask)
    ops.update(rotate=round(angle, 2), perspective=round(float(jitter), 1))

    if p["shadow"]:
        depth = float(rng.uniform(p["shadow"] / 2, p["shadow"]))
        img = _shadow(img, depth, rng)
        ops["shadow"] = round(depth, 3)
    if p["blur"]:
        sigma = float(rng.uniform(p["blur"] / 2, p["blur"]))
        img = cv2.GaussianBlur(img, (0, 0), sigma)
        ops["blur"] = round(sigma, 2)
    if p["noise"]:
        img = img + rng.normal(0, p["noise"], size=img.shape)
        ops["noise"] = p["noise"]

    out = img.clip(0, 255).astype(np.uint8)
    quality = int(p["jpeg"])
    ok, buf = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise RuntimeError("JPEG encoding failed")
    ops["jpeg"] = quality
    return buf.tobytes(), ops
