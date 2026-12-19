"""Reusable title treatments and contact prints from the current shot."""

from functools import lru_cache

import cv2 as cv
import numpy as np

from .core import (
    DARK,
    PAPER,
    RED,
    glyph,
    label,
    mix,
    mono,
    paste,
    resize,
    solid,
    u,
)


@lru_cache(8)
def grain(w, h):
    rng = np.random.default_rng(69)
    return (
        rng.normal(0, 5, (h, w)) + resize(rng.normal(0, 3, (h // 8, w // 8)).astype("f"), w, h)
    ).astype("f")


def stock(w, h, color=PAPER):
    return u(np.array(color, dtype="f") + grain(w, h)[:, :, None])


def brush(b, pts, col=RED, width=6):
    cv.polylines(b, [np.int32(pts)], False, col, width, 16)


def icons(b, x, y, size, color):
    loop = np.linspace(0, 2 * np.pi, 90)
    a = np.sin(loop) ** 3
    h = -(13 * np.cos(loop) - 5 * np.cos(loop * 2) - 2 * np.cos(loop * 3) - np.cos(loop * 4)) / 16
    k = max(2, round(size / 7))
    brush(b, np.c_[x + size * a, y + size * h], color, k)
    x += round(size * 3.3)
    cv.ellipse(b, (x, y), (size, size), 0, 90, 403, color, k, 16)
    brush(b, [(x, y + size), (x + size, y + size), (x + 0.72 * size, y + 0.67 * size)], color, k)
    x += round(size * 3.3)
    brush(
        b,
        [
            (x - size, y - size),
            (x + size, y - size),
            (x + 0.4 * size, y + size),
            (x, y),
            (x - size, y - size),
            (x, y),
            (x + size, y - size),
        ],
        color,
        k,
    )


def contact_prints(stills, gold):
    # Preserve actual content. Only vary framing, graphic treatment and colour.
    pool = []
    for j, f in enumerate(stills):
        x, y = 270, 480
        scale = [1.05, 1.9, 1.36, 1.6, 1.3, 1.19][j % 6]
        a = cv.warpAffine(
            resize(f, x, y), cv.getRotationMatrix2D((135, 190), 0, scale), (x, y), borderMode=1
        )
        g = mono(a)
        if j % 6 == 1:
            a = cv.applyColorMap(g[:, :, 0], cv.COLORMAP_OCEAN)
            a = cv.addWeighted(a, 0.60, g, 0.63, 2)
        if j % 6 == 2:
            a = stock(x, y)
            paste(a, g[66:350], 0, 103)
            cv.line(a, (9, 85), (260, 85), DARK, 2)
            label(a, "Edition", 135, 48, 73, DARK, 224, "serif")
            for p in range(402, 460, 7):
                cv.line(a, (10, p), (253, p), DARK, 2)
        if j % 6 == 3:
            a = cv.addWeighted(g, 0.65, solid(gold, x, y), 0.48, -18)
            cv.rectangle(a, (9, 9), (260, 470), DARK, 4)
            label(a, f"{j + 1:02}", 135, 394, 132, DARK, 244, "condensed")
        if j % 6 == 4:
            a[:, 135:] = g[:, 135:]
            cv.line(a, (135, 0), (135, y), gold, 3)
        if j % 6 == 5:
            a = cv.transform(a, np.float32([[1.16, 0, -0.14], [-0.15, 1.11, 0], [-0.08, 0, 1.25]]))
            a[:69] = DARK
            a[-67:] = DARK
            label(a, "•  REC", 55, 35, 24, RED)
            label(a, "TAKE  " + str(j + 1), 135, 447, 29, gold)
        pool.append(a)
    return pool


def written(b, text, x, y, size, width, col, amount=1, angle=0, face="pen", shadow=False):
    if not text:
        return
    a = glyph(text, size, width, face)
    h, w = a.shape
    mat = cv.getRotationMatrix2D((w / 2, h / 2), angle, 1)
    mat[:, 2] += (x - w / 2, y - h / 2)
    mask = cv.warpAffine(a, mat, (b.shape[1], b.shape[0]))
    mask[:, max(0, round(x - w * 0.51 + 1.02 * w * amount)) :] = 0
    if shadow:
        b[:] = mix(
            b, solid(DARK, b.shape[1], b.shape[0]), cv.GaussianBlur(np.roll(mask, 10, 0), (27, 27), 7)
        )
    paste(b, solid(col, b.shape[1], b.shape[0]), 0, 0, mask)
