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
    solid,
    u,
)


class Transitions(Scene):
    def whip_pan(self, f, m, t):
        s = ramp(t, 0.21, 0.67)
        a = camera(f, 1 + 0.12 * s, dx=round(-W * s))
        b = camera(f, 1.23, dx=round(W * (1 - s)))
        x = round(W * (1 - s))
        a[:, x:] = b[:, x:]
        return cv.blur(a, (1 + round(189 * sin(s * pi)), 1))

    def frame_dive(self, f, m, t):
        s = ramp(t, 0.21, 0.83)
        b = resize(cv.GaussianBlur(resize(f, 270, 480), (11, 11), 3), W, H)
        cx, cy = 540, round(389 + 571 * s)
        w = round(268 + 812 * s)
        h = round(476 + 1444 * s)
        cv.rectangle(
            b, (cx - w // 2 - 15, cy - h // 2 - 15), (cx + w // 2 + 15, cy + h // 2 + 15), DARK, 25
        )
        paste(b, resize(f, w, h), cx - w // 2, cy - h // 2)
        return b

    def paper_rip(self, f, m, t):
        rng = np.random.default_rng(114)
        rag = resize(rng.normal(0, 12, (241, 1)).astype("f"), 1, H).reshape(-1, 1)
        d = X - (1250 * ramp(t, 0.06, 0.9) - 92 + rag + 23 * np.sin(Y * 0.009) + 17 * np.sin(Y * 0.029))
        b = cv.convertScaleAbs(mono(f), alpha=0.89, beta=14)
        b[d < 0] = f[d < 0]
        b[(d >= 0) & (d < 22)] = PAPER
        b[(d < 0) & (d > -23)] //= 2
        return b

    def side_by_side(self, f, m, t):
        mid = round(540 + 101 * sin(t * 6))
        b = f.copy()
        a = camera(f, 1.47, 540, 800)
        b[:, :mid] = f[:, 540 - mid // 2 : 540 - mid // 2 + mid]
        b[:, mid:] = mono(a)[:, mid // 2 : mid // 2 + W - mid]
        cv.line(b, (mid, 0), (mid, H), PAPER, 6)
        for j, x in enumerate((mid // 2, (W + mid) // 2)):
            label(b, self.words[j], x, 290, 59, DARK, 342, bg=[PAPER, self.gold][j])
        return b

    def grade_slider(self, f, m, t):
        mid = round(991 - 909 * ramp(t, 0.08, 0.88))
        grade = cv.transform(
            f, np.float32([[1.06, 0.054, -0.14], [-0.08, 1.16, -0.04], [-0.09, 0.01, 1.19]])
        )
        b = f.copy()
        b[:, mid:] = grade[:, mid:]
        cv.line(b, (mid, 0), (mid, H), PAPER, 5)
        cv.circle(b, (mid, 1140), 47, PAPER, -1, 16)
        for dx in [-11, 11]:
            cv.line(b, (mid + dx, 1119), (mid + dx, 1161), DARK, 6)
        label(b, self.words[0], 236, 298, 69, PAPER, 345, bg=DARK)
        label(b, self.words[1], 792, 298, 69, self.gold, 360, bg=DARK)
        return b

    def liquid_lens(self, f, m, t):
        radius = cv.magnitude(X - 540, Y - 858) + 0.01
        s = radius - 1220 * ramp(t, 0.02, 0.94)
        wave = np.exp(-np.square(s / 99))
        factor = 1 + wave * np.sin(s / 23) * 61 / radius
        b = cv.remap(f, (X - 540) * factor + 540, (Y - 858) * factor + 858, 1, borderMode=4)
        b = cv.add(b, cv.cvtColor(u(155 * wave * np.square(np.cos(s / 24))), cv.COLOR_GRAY2BGR))
        b[radius < (-s)] = cv.convertScaleAbs(b, alpha=1.08, beta=4)[radius < (-s)]
        return b

    def window_light(self, f, m, t):
        x = X[::4, ::4] + t * 505
        y = Y[::4, ::4] - 0.44 * x
        bars = ((x % 447 > 54) & (y % 423 > 90)).astype("f")
        light = resize(cv.GaussianBlur(bars, (29, 29), 6), W, H)
        beam = cv.addWeighted(f, 1.03, solid((10, 66, 112)), 0.67, 0)
        return mix(cv.convertScaleAbs(f, alpha=0.69), beam, u(light * 255))
