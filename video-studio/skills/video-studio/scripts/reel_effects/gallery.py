"""Multi-frame compositions using only local slot images and sampled frames."""

from math import cos, pi, sin

import cv2 as cv
import numpy as np

from .core import (
    DARK,
    PAPER,
    RED,
    H,
    Scene,
    W,
    card,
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


class Gallery(Scene):
    def video_mosaic(self, f, m, t):
        # Zoom out from the moving centre tile, then tint the tiles by the live shot.
        count = 1 + 2 * round(2 * ramp(t, 0.06, 0.35) + 14 * ramp(t, 0.31, 0.75))
        w, h = round(W / count) + 1, round(H / count) + 1
        tiles = [resize(self.shot(i), w, h) for i in range(12)]
        rows = []
        for y in range(count):
            row = [tiles[(x * 7 + y * 5 + y * x) % 12] for x in range(count)]
            if y == count // 2:
                row[count // 2] = resize(f, w, h)
            rows.append(np.hstack(row))
        a = resize(np.vstack(rows), W, H)
        tone = cv.resize(resize(f, count, count), (W, H), interpolation=cv.INTER_NEAREST)
        b = cv.addWeighted(tone, 0.96, a, 0.44, -52)
        return mix(a, b, ramp(t, 0.32, 0.69))

    def batch_multiply(self, f, m, t):
        b = solid(DARK)
        for j in range(5):
            for i in range(5):
                k = j * 5 + i
                if k == 12:
                    continue
                s = ramp(t, 0.03 + 0.009 * k, 0.26 + 0.009 * k)
                if s:
                    a = resize(self.shot(k), 206 * s, 368 * s)
                    paste(
                        b, a, 540 + (i - 2) * 215 - a.shape[1] / 2, 960 + (j - 2) * 380 - a.shape[0] / 2
                    )
        w = round(990 - 570 * ramp(t, 0.1, 0.5))
        rounded(b, 530 - w / 2, 950 - w * 0.89, w + 20, 1.78 * w + 20, self.gold)
        paste(b, resize(f, w, w * 16 / 9), 540 - w / 2, 960 - w * 8 / 9)
        label(b, self.words[0], 540, 1320, 74, DARK, 700, bg=self.gold)
        return b

    def red_thread(self, f, m, t):
        rng = np.random.default_rng(90)
        b = solid((71, 125, 166))
        grain = rng.normal(0, 16, (480, 270)).astype("f")
        b = u(b + resize(grain, W, H)[:, :, None])
        pins = [(300, 257), (775, 652), (317, 1029)]
        for i, (x, y) in enumerate(pins):
            s = ramp(t, 0.04 + i * 0.15, 0.25 + i * 0.15)
            if s == 0:
                continue
            photo = solid(PAPER, 445, 534)
            paste(photo, resize((self.shot(i) if i != 1 else f), 393, 698)[98:503], 26, 24)
            label(photo, self.words[i], 221, 478, 64, DARK, 380)
            card(b, photo, x, y + 228, 445 * s, 534 * s, [-8, 9, -6][i])
            if i:
                a = pins[i - 1]
                cv.line(
                    b, a, (round(a[0] * (1 - s) + x * s), round(a[1] * (1 - s) + y * s)), RED, 11, 16
                )
            cv.circle(b, (x, y), 23, RED, -1, 16)
            cv.circle(b, (x - 7, y - 6), 6, PAPER, -1, 16)
        return b

    def camera_roll(self, f, m, t):
        b = solid((15, 14, 13))
        move = round(584 * (1 - ramp(t, 0.05, 0.47)))
        for j in range(-1, 4):
            for i in range(3):
                k = j * 3 + i
                paste(
                    b, resize(f if k == 4 else self.shot(k), 352, 575), 4 + 358 * i, 186 + j * 584 + move
                )
        b[:180] = DARK
        label(b, self.words[0], 540, 96, 66, width=700)
        z = ramp(t, 0.48, 0.85)
        card(b, f, 540, 1057 - 97 * z, 352 + 728 * z, 575 + 1345 * z)
        return b

    def film_rush(self, f, m, t):
        b = solid((15, 13, 11))
        for i in range(3):
            reel = solid((18, 18, 19), 368, 2620)
            off = int((1 - t if i == 1 else t) * 1470) % 500
            for j in range(7):
                y = j * 500 - off
                paste(reel, resize(f if i == 1 and j == 3 else self.shot(i * 3 + j), 302, 478), 34, y)
                for x in [5, 341]:
                    for k in range(10):
                        cv.rectangle(reel, (x, y + k * 50), (x + 21, y + k * 50 + 32), PAPER, -1)
            if 0.15 < t < 0.46:
                reel = cv.blur(reel, (1, 15))
            card(b, reel, 540 + (i - 1) * 383, 960, 371, 2620, -7 + 5 * t)
        return b

    def channel_surf(self, f, m, t):
        b = solid((9, 9, 10))
        z = 1 + 1.63 * ramp(t, 0.42, 0.83)
        for j in range(-2, 3):
            for i in range(-1, 2):
                tv = solid((40, 39, 38), 352, 405)
                src = f if i == j == 0 else self.shot(i + 3 * j + int(t * 6))
                tube = resize(src, 310, 551)[48:384].copy()
                if i or j:
                    tube = mix(tube, mono(tube), 0.6)
                tube[::4] = (tube[::4] * 0.68).astype("uint8")
                rounded(tv, 12, 12, 328, 354, (5, 6, 7), 25)
                paste(tv, tube, 21, 21)
                cv.circle(tv, (308, 386), 6, self.gold, -1)
                if not i and not j and 0.22 < t < 0.31:
                    tv[100:195] = np.roll(tv[100:195], 54, axis=1)
                paste(
                    b, resize(tv, 352 * z, 405 * z), 540 + (i * 362 - 176) * z, 950 + (j * 417 - 202) * z
                )
        return b

    def clip_orbit(self, f, m, t):
        b = cv.convertScaleAbs(f, alpha=0.55)
        for side in (0, 1):
            if side:
                b = mix(b, f, m)
            for i in range(9):
                a = 2 * pi * (i / 9 + t * 0.57)
                if int(sin(a) > 0) != side:
                    continue
                z = 1 + 0.34 * sin(a)
                card(
                    b,
                    cv.copyMakeBorder(self.shot(i), 7, 7, 7, 7, 0, value=PAPER),
                    540 + 437 * cos(a),
                    1030 + 330 * sin(a),
                    155 * z,
                    267 * z,
                    10 * cos(a),
                    0.13 * cos(a),
                )
        return b

    def cloud_sync(self, f, m, t):
        b = cv.addWeighted(f, 0.56, solid((116, 61, 26)), 0.44, 0)
        for i in range(5):
            s = ramp(t, 0.07 + 0.09 * i, 0.4 + 0.09 * i)
            if s >= 1:
                continue
            x = 343 - 211 * sin(s * pi) + 183 * s
            y = 1300 - 880 * s
            card(b, self.shot(i), x, y, 182 - 105 * s, 318 - 187 * s, 10 - 33 * s)
            for j in range(8):
                cv.circle(
                    b,
                    (round(x + 67 * sin(j * 19 + t * 6)), round(y + 140 + j * 14)),
                    6 - j // 2,
                    PAPER,
                    -1,
                )
        label(b, self.words[0], 334, 1480, 63, DARK, 460, bg=(255, 207, 138))
        for x, y, r in [(384, 417, 97), (523, 351, 145), (674, 409, 107)]:
            cv.circle(b, (x, y), r, (239, 154, 45), -1, 16)
        cv.rectangle(b, (385, 364), (674, 515), (239, 154, 45), -1)
        if t < 0.74:
            cv.arrowedLine(b, (534, 467), (534, 303), PAPER, 20, 16, tipLength=0.36)
        else:
            cv.polylines(b, [np.int32([(450, 390), (506, 450), (624, 317)])], False, PAPER, 21, 16)
        return b
