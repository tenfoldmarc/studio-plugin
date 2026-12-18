"""Depth effects use the Studio subject matte. Tracking runs on the live shot."""

from math import sin

import cv2 as cv
import numpy as np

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
    label,
    mix,
    mono,
    ramp,
    resize,
    solid,
    u,
)


class Portrait(Scene):
    def layer_split(self, f, m, t):
        b = solid(DARK)
        s = ramp(t, 0.08, 0.43) * ramp(t, 0.94, 0.64)
        base = cv.inpaint(
            resize(f, 270, 480), np.uint8(resize(m, 270, 480) > 90) * 255, 6, cv.INPAINT_TELEA
        )
        layers = [resize(base, 540, 960), solid((44, 40, 35), 540, 960), f]
        label(layers[1], self.words[0], 270, 381, 151, width=490)
        label(layers[1], self.words[1], 270, 556, 202, self.gold, 490, "serif")
        for i, src in enumerate(layers):
            mask = None if i < 2 else m
            panel = src.copy()
            if i < 2:
                cv.rectangle(panel, (2, 2), (537, 957), PAPER, 5)
            card(
                b,
                panel,
                540 + (i - 1) * 342 * s,
                960 - (i - 1) * 121 * s,
                845 - 507 * s,
                1500 - 450 * s,
                -5 * s,
                0.12 * s,
                mask,
            )
        return b

    def depth_captions(self, f, m, t):
        b = cv.convertScaleAbs(f, alpha=0.43)
        label(b, self.words[0], 540, round(429 + 149 * (1 - ramp(t, 0.08, 0.29))), 420, width=948)
        b = mix(b, f, m)
        if t > 0.26:
            label(
                b,
                self.words[1],
                540,
                round(1206 + 100 * (1 - ramp(t, 0.26, 0.46))),
                210,
                self.gold,
                832,
                "serif",
            )
            cv.line(b, (178, 1336), (round(178 + 722 * ramp(t, 0.34, 0.65)), 1308), self.gold, 7, 16)
        return b

    def frame_break_social(self, f, m, t):
        b = cv.GaussianBlur(resize(f, 90, 160), (17, 17), 5)
        b = cv.convertScaleAbs(resize(b, W, H), alpha=0.4)
        plate = solid(PAPER)
        mask = np.zeros((H, W), "uint8")
        cv.rectangle(mask, (94, 332), (986, 1610), 255, -1)
        # Lower the card under the face so even a centred subject crosses its top.
        top = max(332, min(780, int(np.argmax(np.max(m, axis=1) > 100)) + 90))
        mask[:top] = 0
        plate[top + 129 : 1365, 94:987] = f[top + 129 : 1365, 94:987]
        label(plate, self.words[0], 231, top + 62, 43, DARK, 209)
        for i in range(3):
            cv.circle(plate, (165 + i * 73, 1460), 24, DARK, 6, 16)
        cv.rectangle(plate, (877, 1432), (917, 1489), DARK, 6)
        out = m.copy()
        out[1364:] = 0
        plate = mix(plate, f, out)
        card(b, plate, 540, 961, 1080, 1920, 7 * sin(t * 5), 0, cv.max(mask, out))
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
            b = resize(self.media[0], W, H)
        else:
            rng = np.random.default_rng(21)
            sky = np.uint8(np.linspace([58, 26, 11], [174, 117, 107], 240))[:, None, :]
            b = resize(sky, W, H)
            for layer in range(3):
                for x in range(-73, 1150, 96):
                    y = int(rng.integers(397, 938)) + 175 * layer
                    cv.rectangle(
                        b, (x, y), (x + 90, H), (61 - layer * 13, 35 - layer * 9, 26 - layer * 7), -1
                    )
                    for xx in range(x + 8, x + 86, 14):
                        for yy in range(y + 6, 1610, 23):
                            if rng.random() < 0.34:
                                cv.rectangle(
                                    b, (xx, yy), (xx + 6, yy + 10), PAPER if xx % 3 else self.gold, -1
                                )
            b = cv.GaussianBlur(b, (13, 13), 4)
        b = camera(b, 1.07, dx=54 * t - 27)
        return self.seated(b, f, m)

    def type_tunnel(self, f, m, t):
        b = solid(DARK)
        tile = solid(DARK, 800, 260)
        label(tile, self.words[0], 400, 130, 209, self.gold, 770)
        # Four trapezoidal walls sharing a moving vanishing point.
        for side in range(4):
            panel = np.tile(tile, (8, 1, 1))
            panel = np.roll(panel, round(520 * t), 0)
            x = 540 + 32 * sin(5 * t)
            corners = [(0, 0), (1080, 0), (1080, 1920), (0, 1920)]
            a = np.float32(corners[side])
            c = np.float32(corners[(side + 1) % 4])
            van = np.float32([x, 832])
            pts = np.float32([a, c, van + 0.29 * (c - van), van + 0.29 * (a - van)])
            mat = cv.getPerspectiveTransform(np.float32([[0, 0], [799, 0], [799, 2079], [0, 2079]]), pts)
            cv.warpPerspective(panel, mat, (W, H), dst=b, borderMode=cv.BORDER_TRANSPARENT)
        return self.seated(b, f, m)

    def eye_lock(self, f, m, t):
        x, y = map(round, self.point)
        z = ramp(t, 0.16, 0.39) * ramp(t, 0.86, 0.61)
        b = camera(f, 1 + 0.57 * z, x, y, (540 - x) * z, (785 - y) * z)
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
        label(ink, self.words[0], 540, 295, 122, DARK, 840, "serif")
        cv.line(ink, (142, 379), (940, 355), RED, 8, 16)
        label(ink, self.words[1], 540, 476, 76, (155, 85, 28), 860, "serif")
        for y, start in [(100, 0.05), (404, 0.28)]:
            x = round(68 + 923 * ramp(t, start, start + 0.31))
            b[y : y + 292, :x] = ink[y : y + 292, :x]
            if start < t < start + 0.31:
                cv.line(b, (x, y + 102), (x + 146, y + 180), DARK, 28, 16)
        return self.seated(b, f, m)

    def cutout_type(self, f, m, t):
        b = solid((206, 220, 228))
        b[:, 645:] = (112, 157, 188)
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
                label(tile, ch, 84, 108, 173, DARK if (i + j) % 5 in (2, 4) else PAPER, 152)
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
        return self.seated(mix(b, solid(PAPER), rim), f, m)

    def particle_build(self, f, m, t):
        rng = np.random.default_rng(180)
        back = cv.convertScaleAbs(cv.GaussianBlur(resize(f, 90, 160), (19, 19), 8), alpha=0.45)
        edge = (1.24 - 1.55 * ramp(t, 0.06, 0.85)) * H
        dist = Y - X * 0.27 - edge
        b = mix(resize(back, W, H), f, cv.min(m, u((dist + 20) * 6.375)))
        yy, xx = np.nonzero((m[::6, ::6] > 90) & (abs(dist[::6, ::6]) < 247))
        glow = np.zeros_like(f)
        if len(xx):
            ids = rng.integers(0, len(xx), 9000)
            x = xx[ids] * 6
            y = yy[ids] * 6
            spread = np.maximum(0, -dist[y, x] + 135)
            x = u32(x + spread * rng.normal(0.63, 0.67, len(ids)))
            y = u32(y - spread * rng.random(len(ids)))
            pts = (x >= 0) & (x < W) & (y >= 0) & (y < H)
            glow[y[pts], x[pts]] = self.gold
            spark = cv.dilate(glow, np.ones((4, 4), "uint8"))
            b = cv.addWeighted(b, 1, cv.GaussianBlur(spark, (25, 25), 7), 1.7, 0)
            b = cv.add(b, spark)
        return b

    def tracked_label(self, f, m, t):
        x, y = map(round, self.point)
        b = f.copy()
        cx = min(700, max(380, x + 136))
        below = y > 900
        cy = min(1370, y + 175) if below else max(226, y - 291)
        cv.circle(b, (x, y), round(29 + 5 * sin(18 * t)), self.gold, 5, 16)
        cv.line(b, (x, y + (29 if below else -29)), (cx, cy + (-40 if below else 40)), self.gold, 5, 16)
        label(b, self.words[0], cx, cy, 63, DARK, 563, bg=self.gold)
        return b


def u32(x):
    return x.astype(np.int32)
