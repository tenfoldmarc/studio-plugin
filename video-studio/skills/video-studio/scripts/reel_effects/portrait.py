"""Depth effects use the Studio subject matte. Tracking runs on the live shot."""

from math import sin
from pathlib import Path

import cv2 as cv
import numpy as np

from .art import brush, icons, written
from .core import (
    DARK,
    PAPER,
    RED,
    H,
    Scene,
    W,
    X,
    Y,
    camera,
    card,
    glyph,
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


class Portrait(Scene):
    def layer_split(self, f, m, t):
        s = ramp(t, 0.03, 0.36) * ramp(t, 0.98, 0.69)
        b = solid((25, 21, 19))
        # Separate the room above the subject and leave the lower panel in soft focus.
        top = int(np.argmax(m[:, 340:740].max(axis=1) > 120))
        wall = resize(f[: max(380, top), :, :], 540, 492)
        back = resize(cv.GaussianBlur(resize(f, 32, 56), (15, 15), 6), 540, 960)
        back[:492] = wall
        back[492:] = cv.convertScaleAbs(back[492:], alpha=0.54)
        art = solid((51, 39, 27), 540, 960)
        label(art, self.words[0].upper(), 265, 369, 248, width=467, face="condensed")
        written(art, self.words[1], 266, 557, 322, 493, self.gold, 1, 7, "serif")
        # The type panel peels left, with a live subject in front and the set sliding right.
        for i, plate in [(1, back), (-1, art), (0, resize(f, 540, 960))]:
            alpha = None
            if i == 0:
                alpha = resize(m, 540, 960)
                alpha = cv.max(alpha, np.full_like(alpha, 24))
                cv.rectangle(alpha, (2, 2), (537, 957), 230, 5)
            cv.rectangle(plate, (2, 2), (537, 957), PAPER, 4)
            card(
                b,
                plate,
                540 + i * s * 349,
                953 - i * s * 126,
                1050 - s * 705,
                1866 - s * 847,
                -7 * s,
                0.117 * s,
                alpha,
            )
        return b

    def depth_captions(self, f, m, t):
        b = cv.convertScaleAbs(f, alpha=0.35)
        title = self.words[0].upper()
        if title:
            g = glyph(title, 654, 936, "condensed")
            h, w = g.shape
            g = resize(g, w, min(h, 480))
            h, w = g.shape
            for j in range(4):
                x0 = j * w // 4
                x1 = (j + 1) * w // 4
                s = ramp(t, j * 0.025, 0.18 + j * 0.025)
                paste(
                    b,
                    solid(PAPER, x1 - x0, h),
                    540 - w / 2 + x0,
                    440 - h / 2 + 252 * (1 - s),
                    u(g[:, x0:x1] * s),
                )
        b = mix(b, f, m)
        p = ramp(t, 0.21, 0.43)
        if p and self.words[1]:
            written(b, self.words[1], 539, 1120 + 83 * (1 - p), 242, 841, self.gold, p, 6, "serif", True)
            a = np.linspace(0, ramp(t, 0.35, 0.64), 100)
            brush(b, np.c_[172 + 719 * a, 1305 - 84 * a - 24 * np.sin(np.pi * a)], self.gold, 7)
        return b

    def frame_break_social(self, f, m, t):
        b = resize(cv.GaussianBlur(resize(f, 90, 160), (17, 17), 6), W, H)
        b = cv.convertScaleAbs(b, alpha=0.34)
        plate = solid(PAPER)
        mask = np.zeros((H, W), "uint8")
        if "top" not in self.cache:
            cols = m[:, 401:679]
            self.cache["top"] = int(np.clip(np.argmax(cols.max(axis=1) > 138) + 104, 358, 669))
        top = self.cache["top"]
        rounded(mask, 95, top, 888, 1595 - top, 255, 55)
        plate[top + 126 : 1354, 95:984] = f[top + 126 : 1354, 95:984]
        # Use a real frame for the avatar. Do not invent engagement counts.
        thumb = resize(f[530:940, 335:745], 71, 71)
        alpha = np.zeros((71, 71), "uint8")
        cv.circle(alpha, (35, 35), 35, 255, -1, 16)
        paste(plate, thumb, 124, top + 28, alpha)
        for x in [855, 890, 925]:
            cv.circle(plate, (x, top + 66), 7, DARK, -1, 16)
        icons(plate, 168, 1414, 34, DARK)
        brush(
            plate,
            [(882, 1384), (932, 1384), (932, 1452), (907, 1439), (882, 1452), (882, 1384)],
            DARK,
            6,
        )
        label(plate, self.words[0], 540, 1510, 56, DARK, 764)
        front = m.copy()
        front[1353:] = 0
        # The bottom of the cutout stays inside the post, keeping the toolbar clean.
        front[1270:1353, :95] = 0
        front[1270:1353, 984:] = 0
        plate = mix(plate, f, front)
        z = 1.39 - 0.41 * ramp(t, 0, 0.38) + 0.14 * ramp(t, 0.59, 0.89)
        card(
            b,
            plate,
            540,
            932,
            1080 * z,
            1920 * z,
            7 * sin(5 * t),
            0.025 * sin(6 * t),
            cv.max(mask, front),
        )
        return b

    def seated(self, b, f, m):
        # Keep a desk or foreground in front of the background when the matte ends at the waist.
        rows = np.flatnonzero(np.max(m, axis=1) > 120)
        if len(rows) and rows[-1] < H - 4:
            y = int(rows[-1])
            m = cv.max(m, u((Y - y + 70) * 4))
        return mix(b, f, m)

    def set_change(self, f, m, t):
        if self.media:
            evening = camera(resize(self.media[0], W, H), 1.09, dx=72 * t - 36)
        else:
            if "night" not in self.cache:
                img = cv.imdecode(np.fromfile(Path(__file__).parent / "blue-hour.jpg", "uint8"), 1)
                self.cache["night"] = cv.GaussianBlur(img, (19, 19), 4)
            x0 = round(118 + 106 * ramp(t, 0.13, 0.91))
            sky = self.cache["night"][:, x0 : x0 + W].copy()
            for x in (round(62 - 105 * t), round(1094 - 132 * t)):
                cv.rectangle(sky, (x - 9, 0), (x + 12, 1080), (15, 9, 8), -1)
                cv.line(sky, (x + 10, 0), (x + 10, 1079), (74, 54, 40), 3)
            evening = cv.transform(f, np.diag(np.float32([0.61, 0.43, 0.38])))
            evening[:1080] = mix(evening[:1080], sky, u((1080 - Y[:1080]) * 2.7))
            evening = cv.add(
                evening,
                cv.cvtColor(u(16 * np.exp(-(((X + 0.23 * Y - 1140) / 60) ** 2))), cv.COLOR_GRAY2BGR),
            )
        # Match the subject's edge light to the new environment.
        edge = cv.subtract(m, cv.GaussianBlur(m, (31, 31), 9)).astype("f") / 255
        lit = cv.transform(f, np.diag(np.float32([1.03, 0.95, 0.91])))
        rim = cv.merge([edge * (128 - X * 0.08), edge * 68, edge * (29 + 0.102 * X)])
        lit = cv.add(lit, u(rim))
        q = ramp(t, 0.06, 0.43)
        d = Y + 0.235 * X + 56 * np.cos(0.0032 * X) - (2480 * q - 112)
        b = mix(f, evening, u(130 - d * 2.8))
        halo = u(142 * np.exp(-((d / 73) ** 2)) * sin(q * 3.14159))
        b = cv.add(b, cv.merge([halo, halo // 2, halo // 5]))
        return self.seated(b, mix(f, lit, q), m)

    def type_tunnel(self, f, m, t):
        b = solid(DARK)
        tile = solid(DARK, 800, 260)
        if self.words[0]:
            g = resize(glyph(self.words[0], 245, 1210, "bold"), 780, 229)
            paste(tile, solid(self.gold, 780, 229), 10, 14, g)
        # Four trapezoidal walls sharing a moving vanishing point.
        for side in range(4):
            panel = np.tile(tile, (5, 1, 1))
            panel = np.roll(panel, round(520 * t), 0)
            x = 540 + 32 * sin(5 * t)
            corners = [(0, 0), (1080, 0), (1080, 1920), (0, 1920)]
            a = np.float32(corners[side])
            c = np.float32(corners[(side + 1) % 4])
            van = np.float32([x, 832])
            pts = np.float32([a, c, van + 0.29 * (c - van), van + 0.29 * (a - van)])
            mat = cv.getPerspectiveTransform(np.float32([[0, 0], [799, 0], [799, 1299], [0, 1299]]), pts)
            cv.warpPerspective(panel, mat, (W, H), dst=b, borderMode=cv.BORDER_TRANSPARENT)
        return self.seated(b, f, m)

    def eye_lock(self, f, m, t):
        x, y = map(round, self.point)
        z = ramp(t, 0.16, 0.39) * ramp(t, 0.86, 0.61)
        b = camera(f, 1 + 1.06 * z, x, y, (540 - x) * z, (785 - y) * z)
        b = mix(b, mono(b), z * 0.87)
        x, y = round(x + (540 - x) * z), round(y + (785 - y) * z)
        for a in [-1, 1]:
            for c in [-1, 1]:
                v = (x + a * 198, y + c * 65)
                cv.line(b, v, (v[0] - a * 39, v[1]), self.gold, 6, 16)
                cv.line(b, v, (v[0], v[1] - c * 27), self.gold, 6, 16)
        return b

    def whiteboard(self, f, m, t):
        b = solid((220, 223, 227))
        cv.rectangle(b, (52, 92), (1024, 1410), PAPER, -1)
        for x, c in [(105, RED), (175, (178, 86, 24))]:
            cv.circle(b, (x, 159), 24, c, -1, 16)
        ink = b.copy()
        written(ink, self.words[0], 540, 293, 137, 824, DARK, 1, 2)
        cv.line(ink, (142, 379), (940, 355), RED, 8, 16)
        written(ink, self.words[1], 540, 490, 92, 865, (155, 85, 28))
        for y, start in [(100, 0.05), (404, 0.28)]:
            x = round(68 + 923 * ramp(t, start, start + 0.31))
            b[y : y + 292, :x] = ink[y : y + 292, :x]
            if start < t < start + 0.31:
                cv.line(b, (x, y + 102), (x + 161, y + 184), DARK, 31, 16)
                cv.line(b, (x + 22, y + 113), (x + 126, y + 166), PAPER, 28, 16)
                cv.line(b, (x + 120, y + 164), (x + 158, y + 184), (145, 66, 24), 26, 16)
        return self.seated(b, f, m)

    def cutout_type(self, f, m, t):
        b = solid((206, 220, 228))
        edge = 811 - Y * 0.16 + 23 * np.sin(Y / 87) + 9 * np.sin(Y / 14) + 5 * np.sin(Y / 3)
        b[X > edge] = PAPER
        b[X > edge + 17] = (112, 157, 188)
        rng = np.random.default_rng(47)
        paper = resize(rng.normal(0, 9, (768, 432)).astype("f"), W, H)
        b = u(b + paper[:, :, None])
        for j, text in enumerate(self.words):
            step = min(780 / max(1, len(text)), 163)
            for i, ch in enumerate(text):
                if ch == " ":
                    continue
                s = ramp(t, 0.05 + i * 0.021 + j * 0.112, 0.17 + i * 0.021 + j * 0.112)
                if not s:
                    continue
                tile = solid([DARK, RED, PAPER, (136, 69, 27), self.gold][(i + j) % 5], 169, 216)
                cv.rectangle(tile, (2, 2), (166, 213), PAPER, 7)
                label(
                    tile,
                    ch,
                    84,
                    108,
                    192,
                    DARK if (i + j) % 5 in (2, 4) else PAPER,
                    152,
                    "condensed" if i % 2 else "bold",
                )
                card(
                    b,
                    tile,
                    540 + (i - (len(text) - 1) / 2) * step,
                    254 + 181 * j + 12 * sin(i * 13),
                    step * 1.03 * s,
                    193 * s,
                    8 * sin(i + 9 * j),
                )
        rim = cv.dilate(m, cv.getStructuringElement(cv.MORPH_ELLIPSE, (29, 29)))
        phase = ramp(t, 0.63, 0.91)
        tear = X + Y * 0.24 - 1742 * phase + 18 * np.sin(Y / 32) + 7 * np.cos(Y / 5)
        b[tear < 0] = f[tear < 0]
        b[(tear >= 0) & (tear < 14)] = PAPER
        return self.seated(mix(b, solid(PAPER), rim), f, m)

    def particle_build(self, f, m, t):
        # A deterministic, face-first reveal. Each pixel has a stable arrival time.
        if "wave" not in self.cache:
            rng = np.random.default_rng(7126)
            phase = (
                0.04
                + 0.46 * (Y - 520) / 1090
                + 0.31 * X / W
                + 0.027 * np.sin(Y / 66)
                + 0.044 * np.sin(0.009 * X - 0.004 * Y)
            )
            for w, h, amp in [(7, 11, 0.03), (31, 54, 0.018), (87, 141, 0.012)]:
                phase += resize(rng.normal(0, amp, (h, w)).astype("f"), W, H)
            py, px = np.nonzero(rng.random((H, W)) < 0.10)
            self.cache["wave"] = (phase, px, py, rng.random((len(px), 5), dtype="f"))
            # A clean plate reconstructed solely from this frame.
            ma = cv.dilate(resize(m, 216, 384), np.ones((11, 11), "uint8"))
            small = cv.inpaint(resize(f, 216, 384), np.uint8(ma > 25) * 255, 8, cv.INPAINT_TELEA)
            self.cache["room"] = resize(cv.GaussianBlur(small, (13, 13), 4), W, H)
        phase, px, py, rnd = self.cache["wave"]
        p = -0.09 + 1.18 * t
        front = u((p - phase + 0.026) * 4810)
        back = mix(f, self.cache["room"], cv.dilate(m, np.ones((35, 35), "uint8")))
        b = mix(back, f, front)
        dt = phase[py, px] - p + 0.066 * (rnd[:, 1] - 0.45)
        ids = (dt < 0.405) & (dt > -0.009) & (m[py, px] > 75)
        flame = np.zeros_like(f)
        if ids.any():
            x = px[ids]
            y = py[ids]
            v = rnd[ids]
            dist = np.maximum(dt[ids], 0) * 2.4
            radius = dist**1.6
            theta = radius * 4.87 + v[:, 3] * 3.17 + y * 0.006
            sx = np.int32(
                x
                - radius * (0.78 + 0.38 * v[:, 0]) * (1196 + 270 * np.cos(theta))
                + 87 * dist * np.sin(theta + x * 0.002)
            )
            sy = np.int32(
                y
                + radius * (464 * np.sin(theta) + 162 * (v[:, 4] - 0.5))
                + 59 * dist * np.cos(theta * 2.2)
            )
            good = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
            colors = f[y, x] * (0.76 + v[:, 4:5] * 0.87)
            colors[v[:, 2] > 0.90] = [87, 189, 255]
            flame[sy[good], sx[good]] = u(colors[good])
            grain = cv.dilate(flame, np.ones((2, 2), "uint8"))
            glow = resize(cv.GaussianBlur(resize(grain, 270, 480), (17, 17), 4), W, H)
            b = cv.addWeighted(b, 1, glow, 0.86, 0)
            b = cv.addWeighted(b, 1, grain, 0.65, 0)
        return self.portrait(b, 1.44 - 0.26 * ramp(t, 0.1, 0.78))

    def tracked_label(self, f, m, t):
        x, y = map(round, self.point)
        b = f.copy()
        cx = min(710, max(369, x + (158 if x < 510 else -158)))
        below = y > 900
        cy = min(1370, y + 175) if below else max(226, y - 291)
        cv.circle(b, (x, y), round(29 + 5 * sin(18 * t)), self.gold, 5, 16)
        side = 1 if below else -1
        brush(b, [(x, y + 29 * side), (x, y + 81 * side), (cx, cy - side * 40)], self.gold, 5)
        cv.circle(b, (x, y), 9, self.gold, -1, 16)
        label(b, self.words[0], cx, cy, 63, DARK, 563, bg=self.gold)
        return b


def u32(x):
    return x.astype(np.int32)
