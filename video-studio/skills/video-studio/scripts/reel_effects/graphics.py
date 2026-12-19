"""Editable UI, paper and kinetic type."""

from math import pi, sin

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
from .screen import dive


class Graphics(Scene):
    def prompt_to_edit(self, f, m, t):
        s = ramp(t, 0.39, 0.63)
        noir = cv.convertScaleAbs(mono(f), alpha=1.24, beta=-23)
        shade = resize((np.sin(np.arange(1920)[:, None] * 0.010) ** 10).astype("f"), W, H)
        noir = mix(noir, cv.convertScaleAbs(noir, alpha=0.73), u(shade * 105))
        b = mix(f, noir, s)
        rounded(b, 100, 1058, 875, 195, (93, 84, 81), 52)
        rounded(b, 103, 1061, 869, 189, DARK, 49)
        cv.circle(b, (163, 1158), 28, (76, 71, 69), -1)
        cv.line(b, (150, 1158), (176, 1158), PAPER, 4)
        cv.line(b, (163, 1145), (163, 1171), PAPER, 4)
        text = self.words[0]
        label(b, text[: round(len(text) * ramp(t, 0.08, 0.38))], 505, 1154, 73, width=578)
        cv.circle(b, (888, 1147), round(60 - 11 * sin(s * pi)), self.gold, -1, 16)
        cv.arrowedLine(b, (888, 1173), (888, 1121), DARK, 7, 16, tipLength=0.43)
        return b

    def hook_rewrite(self, f, m, t):
        b = f.copy()
        paper = stock(882, 316)
        label(paper, "FIRST DRAFT", 132, 34, 29, DARK, 204)
        for x in (36, 846):
            cv.circle(paper, (x, 32), 6, (100, 108, 118), -1, 16)
        label(paper, self.words[0], 441, 92, 68, DARK, 800)
        cv.line(paper, (49, 100), (round(49 + 785 * ramp(t, 0.12, 0.38)), 84), RED, 10, 16)
        text = self.words[1]
        written(paper, text, 441, 205, 110, 787, RED, ramp(t, 0.32, 0.66), 2)
        cv.line(paper, (59, 278), (round(59 + 752 * ramp(t, 0.61, 0.77)), 269), RED, 5, 16)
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
        word = self.words[1]
        if not word:
            return f
        if "paper" not in self.cache:
            base = stock(W, H, self.gold)
            for x in (79, 1001):
                for y in (170, 1670):
                    cv.line(base, (x - 14, y), (x + 14, y), DARK, 3)
                    cv.line(base, (x, y - 14), (x, y + 14), DARK, 3)
            written(base, self.words[0], 528, 332, 333, 694, DARK, 1, 5, "serif")
            cut = np.zeros((H, W), "uint8")
            if word.upper() == "TIP":
                cv.rectangle(cut, (34, 501), (366, 644), 255, -1)
                cv.rectangle(cut, (128, 600), (279, 1281), 255, -1)
                cv.rectangle(cut, (395, 501), (677, 1281), 255, -1)
                cut[501:1281, 706:1043] = resize(glyph("P", 884, 674, "condensed"), 337, 780)
            else:
                cut[501:1281, 38:1042] = resize(glyph(word, 660, 1040, "bold"), 1004, 780)
            self.cache["paper"] = (base, cut)
        base, cut = self.cache["paper"]
        base = base.copy()
        if self.words[0]:
            cv.ellipse(
                base,
                (531, 340),
                (229, 143),
                -11,
                -116,
                -115 + round(383 * ramp(t, 0.29, 0.51)),
                RED,
                8,
                16,
            )
        s = ramp(t, 0.02, 0.25) * ramp(t, 0.96, 0.68)
        z = 1 / max(s, 0.13)
        rot = 1.9 * sin(7 * t) * s
        stockimg = camera(base, z, 540, 801, angle=rot)
        mask = camera(cut, z, 540, 801, angle=rot)
        face = self.portrait(f, 1.03, 804)
        ink = cv.addWeighted(mono(face), 0.92, solid(PAPER), 0.08, 0)
        shade = cv.GaussianBlur(np.roll(mask, (13, 11), (0, 1)), (23, 23), 6)
        ink = mix(cv.convertScaleAbs(ink, alpha=0.56), ink, shade)
        return mix(stockimg, ink, mask)

    def phone_dive(self, f, m, t):
        return dive(self, f, t)

    def front_page(self, f, m, t):
        b = cv.convertScaleAbs(mono(f), alpha=0.47)
        paper = stock(W, H)
        label(paper, self.words[0], 540, 189, 186, DARK, 945, "serif")
        for y in (74, 301, 321, 1487):
            cv.line(paper, (62, y), (1017, y), DARK, 6)
        label(paper, self.words[1], 540, 422, 133, DARK, 927, "serif")
        label(paper, "THE WEEKEND EDITION", 540, 64, 29, DARK, 660)
        photo = mono(self.portrait(f, 1.40, 927))
        photo[::4] = cv.convertScaleAbs(photo[::4], alpha=0.89)
        paste(paper, photo[415:1445, 77:1003], 77, 521)
        rng = np.random.default_rng(38)
        for i in range(3):
            for y in range(1596, 1842, 19):
                cv.line(paper, (77 + i * 319, y), (int(rng.integers(300, 362)) + i * 319, y), DARK, 7)
        for sign in [-1, 1]:
            card(b, paper, 540 + sign * 146, 987, 996, 1740, sign * (13 - 4 * t))
        z = 0.83 + 0.61 * ramp(t, 0.53, 0.95)
        card(b, paper, 540, 960, 1080 * z, 1920 * z, -8 + 12 * t)
        return b

    def prompt_pull(self, f, m, t):
        b = cv.convertScaleAbs(f, alpha=0.8)
        rounded(b, 93, 165, 885, 428, DARK, 38)
        for j, text in enumerate(self.words):
            label(b, text, 535, 234 + 92 * j, 58, self.gold if j == 0 else PAPER, 804)
        label(b, "Copy", 873, 234, 32, PAPER, 115, bg=(70, 62, 60))
        b = camera(b, 1.04, angle=3.6)
        s = ramp(t, 0.22, 0.58)
        label(b, self.words[2], 535, round(418 + 778 * s), round(58 + 35 * s), DARK, 802, bg=self.gold)
        return b

    def tutorial_split(self, f, m, t):
        b = solid(DARK)
        if self.media:
            paste(b, resize(self.media[0], 1080, 1920)[520:1250], 0, 0)
        else:
            for x, c in zip((62, 104, 146), (RED, self.gold, (112, 215, 86))):
                cv.circle(b, (x, 95), 12, c, -1, 16)
            label(b, self.words[0], 540, 103, 65, width=630)
            cv.line(b, (10, 170), (1070, 170), (70, 62, 56), 3)
            label(b, "Aspect ratio", 663, 264, 42, width=490)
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
            rounded(b, x - 132, 1048, 264, 260, (39, 34, 33), 40)
            for j in range(5):
                v = 137 + 18 * j
                rounded(b, x - 129, 1057 - j * 4, 258, 238, (v - 8, v, v + 8), 39)
            rounded(b, x - 129, y - 121, 258, 236, self.gold if hit > 0.3 else PAPER, 39)
            if self.words[i].lower() in ("command", "cmd", "⌘"):
                for dx in (-1, 1):
                    for dy in (-1, 1):
                        cv.circle(b, (x + dx * 57, y - 15 + dy * 57), 24, DARK, 9, 16)
                for side in [-33, 33]:
                    cv.line(b, (x + side, y - 72), (x + side, y + 42), DARK, 10, 16)
                    cv.line(b, (x - 57, y + side - 15), (x + 57, y + side - 15), DARK, 10, 16)
                label(b, "Command", x, y + 88, 30, DARK, 180)
            else:
                label(b, self.words[i], x, y, 127, DARK, 202)
            cv.line(b, (x - 81, y - 103), (x + 81, y - 103), PAPER, 4, 16)
        label(b, "+", 540, 1150, 74, bg=DARK)
        if t > 0.42:
            label(b, self.words[2], 540, 1415, 55, PAPER, 398, bg=DARK)
        return b
