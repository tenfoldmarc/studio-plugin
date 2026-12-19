"""Multi-frame compositions using only local slot images and sampled frames."""

from math import cos, pi, sin

import cv2 as cv
import numpy as np

from .art import stock, written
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
    paste,
    ramp,
    resize,
    rounded,
    solid,
    u,
)


class Gallery(Scene):
    def video_mosaic(self, f, m, t):
        # Sample a continuous zoom through a contact sheet. Keep the live shot in the middle.
        a = ramp(t, 0.09, 0.35)
        b = ramp(t, 0.27, 0.74)
        cols = 1 + 2.26 * a * 10.1**b + 10.7 * ramp(t, 0.49, 0.77)
        w = max(29, round(W / cols))
        h = max(52, round(H / cols))
        size = (min(342, w), min(608, h))
        ww, hh = size
        if "positions" not in self.cache:
            self.cache["positions"] = np.random.default_rng(33).integers(0, 12, (39, 39))
        ids = self.cache["positions"]
        ids[19, 19] = 12
        atlas = np.vstack(
            [
                np.hstack(
                    [resize(self.shot(5 * j + i) if 5 * j + i != 12 else f, ww, hh) for i in range(5)]
                )
                for j in range(3)
            ]
        )
        xx, yy = np.meshgrid(np.arange(W, dtype="f"), np.arange(H, dtype="f"))
        x = 19.5 + (xx / W - 0.5) * cols
        y = (
            19.5
            + (yy / H - 0.5) * cols
            + 0.16 * (x - 19.5) * sin(pi * b)
            + 0.12 * np.sin(np.floor(x) * 4) * sin(pi * a)
        )
        ix = np.int32(x)
        iy = np.int32(y)
        k = ids[iy % 39, ix % 39]
        px = x - ix
        py = y - iy
        res = cv.remap(
            atlas, np.float32(k % 5 * ww + px * (ww - 1)), np.float32(k // 5 * hh + py * (hh - 1)), 1
        )
        if t < 0.33:
            keep = cv.warpAffine(
                f,
                np.float32([[1 / cols, 0, 540 * (1 - 1 / cols)], [0, 1 / cols, 960 * (1 - 1 / cols)]]),
                (W, H),
            )
            cv.copyTo(keep, np.uint8(k == 12), res)
        tone = ramp(t, 0.36, 0.73)
        if tone:
            face = self.portrait(f, 1.43)
            sample = resize(face, 33, 33)
            block = cv.resize(sample, (W, H), interpolation=0)
            target = mix(block, face, ramp(t, 0.52, 0.83) * 0.84)
            res = mix(res, cv.addWeighted(target, 1.02, res, 0.39, -45), tone)
        return res

    def batch_multiply(self, f, m, t):
        b = solid(DARK)
        for j in range(5):
            for i in range(5):
                k = j * 5 + i
                if k == 12:
                    continue
                s = ramp(t, 0.03 + 0.009 * k, 0.26 + 0.009 * k)
                if s:
                    a = resize(self.shot((k * 7 + j * 3 + (i + j) % 3) % 13), 206 * s, 368 * s)
                    paste(
                        b, a, 540 + (i - 2) * 215 - a.shape[1] / 2, 960 + (j - 2) * 380 - a.shape[0] / 2
                    )
        w = round(1010 - 594 * ramp(t, 0.1, 0.49) + 25 * sin(t * 6))
        rounded(b, 530 - w / 2, 950 - w * 0.89, w + 20, 1.78 * w + 20, self.gold)
        paste(b, resize(f, w, w * 16 / 9), 540 - w / 2, 960 - w * 8 / 9)
        label(b, self.words[0], 540, 1180, 74, self.gold, 700, bg=DARK)
        return b

    def red_thread(self, f, m, t):
        rng = np.random.default_rng(90)
        b = solid((71, 125, 166))
        grain = rng.normal(0, 16, (480, 270)).astype("f")
        b = u(b + resize(grain, W, H)[:, :, None])
        cv.line(b, (0, 13), (1080, 13), (53, 78, 87), 32)
        sheet = stock(440, 220)
        written(sheet, "The process", 220, 107, 88, 387, DARK, 1, 0)
        card(b, sheet, 774, 204, 440, 220, 7)
        for x, y in [(104, 777), (983, 1373)]:
            piece = stock(242, 328)
            for j in range(8):
                cv.line(piece, (32, 54 + j * 32), (210 - j % 3 * 24, 54 + j * 32), DARK, 6)
            card(b, piece, x, y, 242, 328, -17)
        pins = [(300, 257), (775, 652), (317, 1029)]
        for i, (x, y) in enumerate(pins):
            s = ramp(t, 0.04 + i * 0.15, 0.25 + i * 0.15)
            if s == 0:
                continue
            photo = solid(PAPER, 445, 534)
            paste(photo, resize((self.shot(i) if i != 1 else f), 393, 698)[98:503], 26, 24)
            written(photo, self.words[i].upper(), 221, 478, 78, 380, DARK)
            if i == 2:
                cv.ellipse(
                    photo, (220, 477), (131, 42), -4, 0, round(360 * ramp(t, 0.52, 0.71)), RED, 5, 16
                )
            card(b, photo, x, y + 228, 445 * s, 534 * s, [-8, 9, -6][i])
            if i:
                a = pins[i - 1]
                cv.line(
                    b, a, (round(a[0] * (1 - s) + x * s), round(a[1] * (1 - s) + y * s)), RED, 11, 16
                )
            cv.circle(b, (x + 7, y + 11), 25, (46, 39, 66), -1, 16)
            cv.circle(b, (x, y), 23, RED, -1, 16)
            cv.circle(b, (x - 7, y - 6), 6, PAPER, -1, 16)
        return cv.warpAffine(
            b, cv.getRotationMatrix2D((540, 960), 4 - 6 * t, 1.12 + 0.07 * t), (W, H), borderMode=4
        )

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
        rounded(b, 795, 47, 194, 89, (64, 58, 55), 40)
        label(b, "Select", 892, 91, 46, PAPER, 151)
        for x in (80, 114, 148):
            cv.circle(b, (x, 93), 6, PAPER, -1, 16)
        z = ramp(t, 0.48, 0.85)
        card(b, f, 540, 1057 - 97 * z, 352 + 728 * z, 575 + 1345 * z)
        b = cv.warpAffine(
            b, cv.getRotationMatrix2D((540, 960), -6 * (1 - z), 1.10 - 0.1 * z), (W, H), borderMode=1
        )
        return b

    def film_rush(self, f, m, t):
        b = solid((15, 13, 11))
        for i in range(3):
            reel = solid((18, 18, 19), 368, 2620)
            pos = round((1 if i == 1 else -1) * (ramp(t, 0.05, 0.66) * 1250 + t * 380) + i * 122)
            off = pos % 500
            for j in range(7):
                y = j * 500 - off
                paste(
                    reel,
                    resize(f if i == 1 and j == 3 else self.shot(i * 3 + j + pos // 500), 302, 478),
                    34,
                    y,
                )
                for x in [5, 341]:
                    for k in range(10):
                        cv.rectangle(reel, (x, y + k * 50), (x + 21, y + k * 50 + 32), PAPER, -1)
            if 0.15 < t < 0.46:
                reel = cv.blur(reel, (1, 31))
            card(b, reel, 540 + (i - 1) * 389, 960, 375, 2620, -10 + 9 * t)
        b = cv.warpAffine(
            b,
            cv.getRotationMatrix2D((540, 960), 0, 1.13 + 0.26 * ramp(t, 0.41, 0.83)),
            (W, H),
            borderMode=1,
        )
        return b

    def channel_surf(self, f, m, t):
        b = solid((9, 9, 10))
        z = 1.18 + 1.78 * ramp(t, 0.34, 0.81)
        yy, xx = np.ogrid[-1:1:300j, -1:1:302j]
        vignette = (1 - 0.48 * (xx**4 + yy**4)).astype("f")
        mask = np.zeros((300, 302), "uint8")
        rounded(mask, 0, 0, 301, 299, 255, 45)
        for j in range(-3, 4):
            for i in range(-1, 2):
                if abs(j) * 347 * z > 960 + 174 * z or abs(i) * 408 * z > 540 + 204 * z:
                    continue
                tv = solid((14, 15, 17), 398, 337)
                rounded(tv, 4, 4, 387, 326, (55, 52, 48), 28)
                rounded(tv, 11, 9, 320, 316, (7, 7, 7), 43)
                src = self.portrait(f, 1.38) if i == j == 0 else self.shot(i + 3 * j + int(t * 5))
                tube = resize(src, 302, 537)[45:345].copy()
                tube = u(tube * vignette[:, :, None])
                tube[::4] = u(tube[::4] * 0.63)
                if 0.225 < t < 0.28 or 0.4 < t < 0.43:
                    tube[67:157] = np.roll(tube[67:157], 46, axis=1)
                paste(tv, tube, 20, 17, mask)
                for cy in [72, 131]:
                    cv.circle(tv, (362, cy), 25, DARK, -1, 16)
                    cv.circle(tv, (362, cy), 19, (94, 94, 97), 3, 16)
                    cv.line(tv, (362, cy), (350, cy - 14), PAPER, 3, 16)
                for y in range(185, 266, 8):
                    cv.line(tv, (347, y), (378, y), DARK, 4)
                cv.circle(tv, (361, 295), 5, RED, -1, 16)
                paste(
                    b, resize(tv, 398 * z, 337 * z), 540 + (i * 408 - 174) * z, 941 + (j * 347 - 171) * z
                )
        return b

    def clip_orbit(self, f, m, t):
        b = cv.addWeighted(f, 0.26, solid((81, 46, 22)), 0.74, 0)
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
                    980 + 352 * sin(a),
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
            x = 326 - 225 * sin(s * pi) + 187 * s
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
        folder = solid((198, 132, 55), 328, 226)
        cv.rectangle(folder, (0, 30), (328, 43), PAPER, -1)
        cv.rectangle(folder, (0, 48), (327, 225), (250, 197, 123), -1)
        label(folder, self.words[0], 164, 134, 60, DARK, 276)
        card(b, folder, 282, 1395, 328, 226, 12)
        matte = np.zeros((H, W), "uint8")
        for x, y, r in [(384, 417, 97), (523, 351, 145), (674, 409, 107)]:
            cv.circle(matte, (x, y), r, 255, -1, 16)
        cv.rectangle(matte, (385, 364), (674, 515), 255, -1)
        small = resize(matte, 270, 480)
        gl = resize(cv.GaussianBlur(small, (35, 35), 11), W, H)
        b = cv.add(b, cv.merge([gl, gl // 2, gl // 6]))
        cloud = solid((222, 117, 38))
        cloud[180:528] = np.linspace([255, 241, 172], [187, 63, 10], 348)[:, None]
        cv.add(
            cloud,
            cv.cvtColor(cv.subtract(matte, cv.GaussianBlur(matte, (35, 35), 11)), cv.COLOR_GRAY2BGR),
            dst=cloud,
        )
        b = mix(b, cloud, matte)
        cv.drawContours(
            b,
            cv.findContours(matte, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)[0],
            -1,
            (255, 255, 192),
            5,
            16,
        )
        if t < 0.74:
            cv.arrowedLine(b, (534, 467), (534, 303), PAPER, 20, 16, tipLength=0.36)
        else:
            cv.polylines(b, [np.int32([(450, 390), (506, 450), (624, 317)])], False, PAPER, 21, 16)
        return b
