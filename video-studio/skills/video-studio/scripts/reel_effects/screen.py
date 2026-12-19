"""Project the live shot into a tracked four-corner screen."""

import cv2 as cv
import numpy as np

from .art import icons
from .core import (
    DARK,
    PAPER,
    H,
    W,
    X,
    Y,
    frames,
    label,
    mix,
    ramp,
    resize,
    rounded,
    solid,
    u,
)


def track(src, n, settings):
    a = int(settings["frame"])
    q = np.float32(settings["corners"])
    if not (0 <= a < n and q.shape == (4, 2) and cv.isContourConvex(q) and cv.contourArea(q) > 1600):
        raise ValueError("Set a valid zero-based frame and four clockwise screen corners.")
    z = min(n - 1, int(settings.get("end", round((n - 1) * 0.72))))
    if z <= a:
        raise ValueError("Screen end must follow its starting frame.")
    result = {}
    prev = region = None
    for i, f in enumerate(frames(src, n)):
        if i < a or i > z:
            continue
        gray = cv.cvtColor(f, cv.COLOR_BGR2GRAY)
        if i > a:
            pts = cv.goodFeaturesToTrack(prev, 190, 0.006, 5, mask=region, blockSize=5)
            if pts is None or len(pts) < 5:
                raise ValueError(
                    "Phone tracking lost. Shorten the track or choose a sharper first frame."
                )
            end, valid, err = cv.calcOpticalFlowPyrLK(
                prev, gray, pts, None, winSize=(29, 29), maxLevel=4
            )
            ok = (valid[:, 0] > 0) & (err[:, 0] < 42)
            mat, kept = (
                cv.estimateAffinePartial2D(pts[ok], end[ok], ransacReprojThreshold=3)
                if ok.sum() >= 5
                else (None, None)
            )
            if mat is None or kept.sum() < 4:
                raise ValueError("Too few phone features. Check the corners and track duration.")
            q = cv.transform(q[None], mat)[0]
        result[i] = q
        region = np.zeros_like(gray)
        cv.fillConvexPoly(region, np.int32(q), 255)
        region = cv.dilate(region, np.ones((13, 13), "uint8"))
        prev = gray
    return result


def dive(self, f, t):
    # From the tracked screen, dolly the camera into its live image.
    if self.device:
        first = min(self.device)
        last = max(self.device)
        if self.slot_frame < first:
            self.cache.setdefault("cover", f.copy())
            return f
        if self.slot_frame > last:
            return f
        q = self.device[self.slot_frame]
        s = (self.slot_frame - first) / (last - first)
    else:
        s = ramp(t, 0.03, 0.91)
        q = np.float32([[531, 521], [922, 405], [1146, 1215], [749, 1331]]) - [90, 0]
        q = np.float32(q)
    d = ramp(s, 0.32, 1) ** 1.55
    target = np.float32([[-7, -47], [1086, -47], [1086, 1967], [-7, 1967]])
    dst = q + (target - q) * d
    dst = (dst - dst.mean(0)) * (1 + 0.27 * np.sin(np.pi * d)) + dst.mean(0)
    h = cv.getPerspectiveTransform(q, dst.astype("f"))
    bg = cv.warpPerspective(f, h, (W, H), borderMode=1)
    blur = ramp(d, 0, 0.5)
    if blur or not self.device:
        bg = mix(
            bg,
            resize(cv.GaussianBlur(resize(bg, 180, 320), (9, 9), 2), W, H),
            blur if self.device else 0.86,
        )
    v = self.portrait(f, 1.5 - 0.45 * d)
    if self.device:
        v = self.portrait(self.cache.get("cover", f), 1.66 - 0.47 * s)
        v = mix(v, f, ramp(s, 0.80, 1))
    v = cv.copyMakeBorder(v, 42, 42, 0, 0, cv.BORDER_REPLICATE)
    screen = np.zeros(v.shape[:2], "uint8")
    rounded(screen, 8, 8, 1064, 1987, 255, 130)
    if not self.device:
        bezel = np.zeros_like(screen)
        rounded(bezel, 27, 27, 1025, 1949, 255, 112)
        v = mix(solid(DARK, W, 2004), v, bezel)
    layer = v.copy()
    label(layer, "Reels", 161, 158, 76, width=210)
    rounded(layer, 405, 43, 270, 63, DARK, 30)
    icons(layer, 132, 1824, 42, PAPER)
    cv.line(layer, (303, 1951), (777, 1951), PAPER, 10, 16)
    v = mix(v, layer, ramp(d, 0.84, 0.21))
    trans = cv.getPerspectiveTransform(
        np.float32([[0, 0], [1079, 0], [1079, 2003], [0, 2003]]), np.float32(dst)
    )
    glass = cv.warpPerspective(v, trans, (W, H), borderMode=1)
    glint = np.exp(-(((X + 0.62 * Y - 558 - 1531 * s) / 102) ** 2))
    light = cv.cvtColor(bg, cv.COLOR_BGR2GRAY)
    gloss = (np.maximum(light.astype("f") - 205, 0) * 0.68 + 22 * glint) * (1 - d)
    glass = cv.add(glass, cv.cvtColor(u(gloss), cv.COLOR_GRAY2BGR))
    mask = cv.warpPerspective(screen, trans, (W, H))
    b = mix(bg, glass, u(mask * ramp(s, -0.04, 0.11)))
    return mix(b, f, ramp(s, 0.88, 1))
