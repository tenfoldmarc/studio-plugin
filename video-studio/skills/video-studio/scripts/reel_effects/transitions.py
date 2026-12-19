"""Optical transitions, colour and light."""

from math import pi, sin

import cv2 as cv
import numpy as np

from .core import (
    DARK,
    PAPER,
    H,
    Scene,
    W,
    X,
    Y,
    camera,
    label,
    mix,
    mono,
    paste,
    ramp,
    resize,
    rounded,
    solid,
    u,
)


class Transitions(Scene):
    def whip_pan(self, f, m, t):
        p = ramp(t, 0.17, 0.56)
        turn = sin(pi * p)
        a = self.portrait(f, 1.26 + 0.13 * p)
        b = self.portrait(f, 1.69 - 0.46 * ramp(t, 0.54, 0.88))
        canvas = np.hstack((a, b))
        mat = cv.getRotationMatrix2D((540 + 1080 * p, 960), -6 * turn, 1 + 0.105 * turn)
        mat[:, 2] += [-1080 * p, -43 * turn]
        out = cv.warpAffine(canvas, mat, (W, H), borderMode=4)
        blur = cv.blur(out, (1 + round(302 * turn), 1), borderType=4)
        blur[:, :, 0] = np.roll(blur[:, :, 0], round(8 * turn), 1)
        blur[:, :, 2] = np.roll(blur[:, :, 2], -round(8 * turn), 1)
        return cv.convertScaleAbs(blur, alpha=1 + 0.076 * turn, beta=6 * turn)

    def frame_dive(self, f, m, t):
        # A wall frame is placed just above the eyes. Lower the scene before travelling into the frame.
        s = ramp(t, 0.24, 0.78)
        x, y = self.eye
        px, py = self.config.get("frame_center") or (x, max(293, y - 445))
        canvas = cv.GaussianBlur(f, (9, 9), 1.7)
        far = cv.GaussianBlur(resize(canvas, 180, 320), (11, 11), 4)
        back = mix(canvas, resize(far, W, H), ramp(t, 0.12, 0.33) * 0.95)
        view = self.portrait(f, 1 + 0.61 * ramp(t, 0.29, 0.71))
        cx = round(px + (540 - px) * s)
        cy = round(py + (960 - py) * s)
        w = round(311 + 769 * s)
        h = round(554 + 1366 * s)
        # Multiple physical mouldings and inner bevel.
        for pad, c in [(17, DARK), (12, (99, 124, 152)), (7, (33, 29, 23)), (3, PAPER)]:
            cv.rectangle(
                back,
                (cx - w // 2 - pad, cy - h // 2 - pad),
                (cx + w // 2 + pad, cy + h // 2 + pad),
                c,
                -1,
                16,
            )
        paste(back, resize(view, w, h), cx - w // 2, cy - h // 2)
        return camera(back, 1 + sin(s * pi) * 0.22, cx, cy)

    def paper_rip(self, f, m, t):
        rng = np.random.default_rng(114)
        rag = sum(
            resize(rng.normal(0, z, (n, 1)).astype("f"), 1, H).reshape(-1, 1)
            for n, z in [(18, 11), (66, 9), (241, 7), (1400, 3)]
        )
        s = ramp(t, 0.12, 0.78)
        d = (X - 502) * (1 + 0.05 * np.cos(Y * 0.006)) + 58 * np.sin(0.003 * Y + 1.4) - rag
        edge = abs(d) - (s * 763 - 37)
        f = self.portrait(f, 1.29 + 0.11 * s)
        old = cv.convertScaleAbs(mono(f), alpha=0.94, beta=9)
        old[:, 0:501] = np.roll(old[:, :501], round(-72 * s), axis=1)
        old[:, 501:] = np.roll(old[:, 501:], round(72 * s), axis=1)
        old[::4] = u(old[::4] * 0.9)
        paper = solid(PAPER)
        paper[:, :, 0] = u(222 + rag)
        paper[:, :, 1] = u(236 + rag * 0.52)
        res = mix(f, old, u(edge * 2.5))
        shadow = u(104 * np.exp(-np.square((edge + 15) / 32)))
        res = mix(res, solid(DARK), shadow)
        mask = u(np.minimum(edge + 3, 19 + rag * 0.34 - edge) * 168)
        return mix(res, paper, mask)

    def side_by_side(self, f, m, t):
        mid = round(540 + 49 * sin(t * 6))
        b = f.copy()
        a = camera(f, 1.40, 540, 800)
        b[:, :mid] = f[:, 540 - mid // 2 : 540 - mid // 2 + mid]
        b[:, mid:] = mono(a)[:, mid // 2 : mid // 2 + W - mid]
        cv.line(b, (mid, 0), (mid, H), PAPER, 6)
        for j, x in enumerate((mid // 2, (W + mid) // 2)):
            text = self.words[j]
            if text:
                rounded(b, x - 145, 245, 290, 107, [PAPER, self.gold][j], 51)
                label(b, text, x, 297, 65, DARK, 247)
        return b

    def grade_slider(self, f, m, t):
        mid = round(1145 - 1230 * ramp(t, 0.1, 0.74))
        # Cool shadows and warm highlights, with a separate raw side.
        v = cv.cvtColor(f, cv.COLOR_BGR2GRAY).astype("f") / 255
        grade = cv.transform(
            f, np.float32([[1.06, 0.03, -0.18], [-0.14, 1.12, -0.07], [-0.09, 0.01, 1.22]])
        )
        shade = np.maximum(0, 1 - v * 1.6)
        grade = u(grade.astype("f") + cv.merge([46 * shade, 37 * shade, 8 * shade]) - 7)
        grade = mix(f, grade, 0.55)
        b = f.copy()
        b[:, max(0, mid) :] = grade[:, max(0, mid) :]
        cv.line(b, (mid, 0), (mid, H), PAPER, 5, 16)
        cv.circle(b, (mid, 1133), 53, PAPER, 5, 16)
        for side in [-1, 1]:
            x = mid + side * 81
            cv.polylines(
                b, [np.int32([(x, 1119), (x + 13 * side, 1133), (x, 1147)])], False, PAPER, 4, 16
            )
        for j, (cx, col) in enumerate(((231, PAPER), (804, self.gold))):
            if (j == 0 and mid > cx + 62) or (j == 1 and mid < cx - 62):
                label(b, self.words[j].upper(), cx, 323, 61, col, 329, bg=DARK)
        return b

    def liquid_lens(self, f, m, t):
        dx = X - 540
        dy = Y - 930
        angle = np.arctan2(dy, dx)
        distance = cv.magnitude(dx, dy) + 0.01
        r = distance * (1 + 0.065 * np.sin(5 * angle + 7 * t) + 0.04 * np.cos(3 * angle - 8 * t))
        wave = r - 1390 * ramp(t, 0.02, 0.89)
        envelope = np.exp(-np.square(wave / 104))
        z = 1 + envelope * np.sin(wave / 16) * 45 / distance
        b = cv.remap(f, dx * z + 540, dy * z + 930, 1, borderMode=4)
        blue = cv.transform(b, np.float32([[1.13, 0.12, 0], [0.04, 1.03, 0], [0.03, 0, 0.93]]))
        b = mix(b, blue, u(127 - 1.4 * wave))
        protect = 1 - 0.73 * np.exp(-(((X - 540) / 208) ** 2) - ((Y - 773) / 241) ** 2)
        stripe = u(166 * protect * envelope * np.cos(wave / 19) ** 8)
        light = cv.add(cv.GaussianBlur(stripe, (35, 35), 11), stripe)
        return cv.add(b, cv.merge([light, light, u(light * 0.90)]))

    def window_light(self, f, m, t):
        x = X[::4, ::4] + t * 469
        y = Y[::4, ::4] - 0.42 * x + 48
        bars = ((x % 505 > 99) & (y % 479 > 142)).astype("f")
        light = resize(cv.GaussianBlur(bars, (29, 29), 6), W, H)
        beam = cv.addWeighted(f, 1.025, solid((7, 57, 109)), 0.64, 0)
        # Preserve skin detail near the centre of the composition.
        light = light * (1 - 0.32 * np.exp(-(((X - 540) / 260) ** 2) - ((Y - 757) / 253) ** 2))
        return mix(cv.convertScaleAbs(f, alpha=0.69), beam, u(light * 255))
