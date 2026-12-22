"""Draw a laid-out receipt as a clean thermal-paper image (grayscale)."""

from __future__ import annotations

import hashlib
import random
from functools import cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from evals.gr_synth.layout import BIG_SCALE, Layout

# Monospace fonts with Greek coverage, looked up by file name so results do not
# depend on fontconfig. Thin fonts are excluded: thermal print is fairly heavy.
FONT_FILES = ("DejaVuSansMono.ttf", "DejaVuSansMono-Bold.ttf", "FreeMonoBold.ttf", "NimbusMonoPS-Bold.otf")
FONT_DIRS = (Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".local/share/fonts")
FONT_SIZE = 22
MARGIN = 18


@cache
def available_fonts() -> tuple[Path, ...]:
    found: dict[str, Path] = {}
    for d in FONT_DIRS:
        if d.is_dir():
            for name in FONT_FILES:
                if name not in found:
                    hit = next(d.rglob(name), None)
                    if hit:
                        found[name] = hit
    fonts = tuple(found[n] for n in FONT_FILES if n in found)
    if not fonts:
        raise RuntimeError(f"none of {FONT_FILES} is installed (Debian: apt install fonts-dejavu-core)")
    return fonts


def font_fingerprint() -> dict[str, str]:
    """Font file -> sha256 prefix, recorded with each generated dataset for reproducibility."""
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in available_fonts()}


def _qr_image(payload: str, size: int) -> Image.Image:
    matrix = cv2.QRCodeEncoder.create().encode(payload)  # 0/255 modules, no quiet zone
    return Image.fromarray(matrix).resize((size, size), Image.Resampling.NEAREST)


def render(lay: Layout, rng: random.Random) -> tuple[np.ndarray, dict]:
    """Return the receipt as a uint8 grayscale array and what was used to draw it."""
    font_path = rng.choice(available_fonts())
    font = ImageFont.truetype(str(font_path), FONT_SIZE)
    big = ImageFont.truetype(str(font_path), round(FONT_SIZE * BIG_SCALE))
    char_w = font.getlength("M")
    line_h = round(FONT_SIZE * 1.35)
    qr_size = 150

    heights = [qr_size + 12 if ln.qr else round(line_h * BIG_SCALE) if ln.big else line_h for ln in lay.lines]
    width_px = round(lay.width * char_w) + 2 * MARGIN
    height_px = sum(heights) + 2 * MARGIN

    paper = rng.randint(236, 252)
    ink = rng.randint(20, 70)
    img = Image.new("L", (width_px, height_px), color=paper)
    draw = ImageDraw.Draw(img)

    y = MARGIN
    for ln, h in zip(lay.lines, heights, strict=True):
        if ln.qr:
            qr = _qr_image(ln.qr, qr_size).point(lambda v: ink if v < 128 else paper)
            img.paste(qr, ((width_px - qr_size) // 2, y + 6))
        elif ln.text:
            f = big if ln.big else font
            text_w = f.getlength(ln.text)
            x = (width_px - text_w) / 2 if ln.align == "center" else MARGIN
            draw.text((x, y), ln.text, font=f, fill=ink, stroke_width=1 if ln.bold else 0, stroke_fill=ink)
        y += h
    return np.asarray(img, dtype=np.uint8).copy(), {"font": font_path.name, "paper": paper, "ink": ink}
