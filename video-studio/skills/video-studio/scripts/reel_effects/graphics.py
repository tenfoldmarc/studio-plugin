"""Editable UI, paper and kinetic type."""

from math import pi, sin

import cv2 as cv
import numpy as np

from .core import (
    DARK,
    PAPER,
    RED,
    H,
    Scene,
    W,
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
)


class Graphics(Scene):
    def prompt_to_edit(self, f, m, t):
        s = ramp(t, 0.39, 0.63)
        noir = cv.convertScaleAbs(mono(f), alpha=1.24, beta=-23)
        b = mix(f, noir, s)
        rounded(b, 100, 1058, 875, 178, DARK, 44)
        text = self.words[0]
        label(b, text[: round(len(text) * ramp(t, 0.08, 0.38))], 477, 1147, 73, width=632)
        cv.circle(b, (888, 1147), round(60 - 11 * sin(s * pi)), self.gold, -1, 16)
        cv.arrowedLine(b, (888, 1173), (888, 1121), DARK, 7, 16, tipLength=0.43)
        return b

    def hook_rewrite(self, f, m, t):
        b = f.copy()
        paper = solid(PAPER, 882, 316)
        label(paper, self.words[0], 441, 92, 68, DARK, 800)
        cv.line(paper, (49, 100), (round(49 + 785 * ramp(t, 0.12, 0.38)), 84), RED, 10, 16)
        text = self.words[1]
        label(paper, text[: round(len(text) * ramp(t, 0.37, 0.72))], 441, 211, 105, RED, 790, "serif")
        rng = np.random.default_rng(44)
        x, y = np.meshgrid(np.arange(882), np.arange(316))
        mask = (
            np.uint8(
                (np.minimum(y, 315 - y) > rng.integers(0, 14, (1, 882)))
                & (np.minimum(x, 881 - x) > rng.integers(0, 11, (316, 1)))
            )
            * 255
        )
        card(b, paper, 540, 1166, 882, 316, 3 * sin(4 * t), mask=mask)
        return b

    def word_mask(self, f, m, t):
        b = solid(self.gold)
        g = glyph(self.words[1], 852, 970, "bold")
        mask = np.zeros((H, W), "uint8")
        h, w = g.shape
        mask[957 - h // 2 : 957 - h // 2 + h, 540 - w // 2 : 540 - w // 2 + w] = g
        z = 1 + 0.64 * ramp(t, 0.52, 0.85)
        mask = camera(mask, z)
        b = mix(b, mono(camera(f, 1.45, 540, 790, dy=130)), mask)
        label(b, self.words[0], 540, 421, 240, DARK, 854, "serif")
        return b

    def phone_dive(self, f, m, t):
        b = resize(cv.GaussianBlur(resize(f, 108, 192), (9, 9), 3), W, H)
        phone = solid((7, 7, 7), 534, 958)
        paste(phone, resize(f, 494, 878), 20, 40)
        rounded(phone, 197, 44, 140, 30, DARK, 14)
        mask = np.zeros((958, 534), "uint8")
        rounded(mask, 0, 0, 533, 957, 255, 55)
        z = ramp(t, 0.22, 0.84)
        card(
            b,
            phone,
            678 - 138 * z,
            977 - 17 * z,
            482 + 704 * z,
            866 + 1250 * z,
            -13 * (1 - z),
            0.09 * (1 - z),
            mask,
        )
        return b

    def front_page(self, f, m, t):
        b = cv.convertScaleAbs(mono(f), alpha=0.47)
        paper = solid(PAPER)
        label(paper, self.words[0], 540, 189, 186, DARK, 945, "serif")
        for y in (74, 301, 321, 1487):
            cv.line(paper, (62, y), (1017, y), DARK, 6)
        label(paper, self.words[1], 540, 422, 113, DARK, 927)
        paste(paper, mono(f)[415:1445, 77:1003], 77, 521)
        rng = np.random.default_rng(38)
        for i in range(3):
            for y in range(1596, 1842, 19):
                cv.line(paper, (77 + i * 319, y), (int(rng.integers(300, 362)) + i * 319, y), DARK, 7)
        z = 0.81 + 0.61 * ramp(t, 0.3, 0.88)
        card(b, paper, 540, 960, 1080 * z, 1920 * z, -8 + 12 * t)
        return b

    def prompt_pull(self, f, m, t):
        b = cv.convertScaleAbs(f, alpha=0.8)
        rounded(b, 93, 165, 885, 428, DARK, 38)
        for j, text in enumerate(self.words):
            label(b, text, 535, 234 + 92 * j, 58, self.gold if j == 0 else PAPER, 804)
        s = ramp(t, 0.22, 0.58)
        label(b, self.words[2], 535, round(418 + 778 * s), round(58 + 23 * s), DARK, 802, bg=self.gold)
        return b

    def tutorial_split(self, f, m, t):
        b = solid(DARK)
        if self.media:
            paste(b, resize(self.media[0], 1080, 1920)[520:1250], 0, 0)
        else:
            label(b, self.words[0], 540, 178, 79, width=896)
            paste(b, resize(f, 220, 391), 122, 265)
            for j, text in enumerate(["16:9", "9:16"]):
                active = j == int(t > 0.41)
                label(
                    b,
                    text,
                    545 + j * 245,
                    359,
                    62,
                    DARK if active else PAPER,
                    191,
                    bg=self.gold if active else (60, 57, 54),
                )
            label(
                b,
                self.words[1] if t < 0.66 else "OK",
                685,
                548,
                68,
                DARK,
                460,
                bg=PAPER if t < 0.66 else self.gold,
            )
            x = round(560 + 211 * ramp(t, 0.12, 0.39) - 89 * ramp(t, 0.41, 0.6))
            y = round(400 + 179 * ramp(t, 0.41, 0.6))
            cv.fillPoly(
                b, [np.int32([(x, y), (x + 12, y + 86), (x + 34, y + 58), (x + 76, y + 54)])], PAPER
            )
        paste(b, f[332:1522], 0, 730)
        cv.line(b, (0, 730), (1080, 730), self.gold, 7)
        return b

    def shortcut_keys(self, f, m, t):
        b = mix(mono(f), f, ramp(t, 0.43, 0.56))
        for i, x in enumerate((366, 714)):
            hit = ramp(t, 0.16 + i * 0.25, 0.23 + i * 0.25) * ramp(t, 0.74, 0.58)
            y = round(1140 + 25 * hit)
            rounded(b, x - 129, 1043, 258, 249, (68, 66, 65), 39)
            rounded(b, x - 129, y - 121, 258, 236, self.gold if hit > 0.3 else PAPER, 39)
            label(b, self.words[i], x, y, 111, DARK, 204)
        label(b, "+", 540, 1150, 74)
        if t > 0.42:
            label(b, self.words[2], 540, 1415, 55, PAPER, 398, bg=DARK)
        return b
