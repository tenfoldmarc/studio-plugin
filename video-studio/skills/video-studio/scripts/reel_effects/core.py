"""Shared 30 fps compositor. All coordinates use a vertical 1080 x 1920 canvas."""

import subprocess as sp
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

cv.setNumThreads(1)
W, H = 1080, 1920
X, Y = np.meshgrid(np.arange(W, dtype="f"), np.arange(H, dtype="f"))
DARK = (25, 21, 18)
PAPER = (238, 246, 250)
RED = (53, 45, 213)


def ramp(t, a, b):
    s = max(0.0, min(1.0, (t - a) / (b - a)))
    return s * s * (3 - 2 * s)


def u(a):
    return np.clip(a, 0, 255).astype("uint8")


def mix(a, b, k):
    if np.isscalar(k):
        return cv.addWeighted(a, 1 - k, b, k, 0)
    mask = cv.cvtColor(k, cv.COLOR_GRAY2BGR)
    return cv.add(cv.multiply(b, mask, scale=1 / 255), cv.multiply(a, 255 - mask, scale=1 / 255))


def solid(c, w=W, h=H):
    return np.full((h, w, 3), c, np.uint8)


def mono(f):
    return cv.cvtColor(cv.cvtColor(f, cv.COLOR_BGR2GRAY), cv.COLOR_GRAY2BGR)


def resize(f, w, h):
    return cv.resize(
        f,
        (max(1, int(w)), max(1, int(h))),
        interpolation=cv.INTER_AREA if w < f.shape[1] else cv.INTER_LINEAR,
    )


def camera(f, z, x=540, y=880, dx=0, dy=0, angle=0):
    m = cv.getRotationMatrix2D((float(x), float(y)), angle, z)
    m[:, 2] += (dx, dy)
    return cv.warpAffine(f, m, (W, H), borderMode=cv.BORDER_REFLECT_101)


def paste(dst, src, x, y, alpha=None):
    h, w = src.shape[:2]
    x, y = round(x), round(y)
    a, b = max(0, -x), max(0, -y)
    c, d = min(w, dst.shape[1] - x), min(h, dst.shape[0] - y)
    if a >= c or b >= d:
        return
    patch = dst[y + b : y + d, x + a : x + c]
    s = src[b:d, a:c]
    patch[:] = s if alpha is None else mix(patch, s, alpha[b:d, a:c])


def card(dst, src, cx, cy, w, h, angle=0, tilt=0, mask=None):
    # Project the four corners of a rotating layer, including its alpha.
    q = np.float32([[-1, -1], [1, -1], [1, 1], [-1, 1]])
    pts = q * np.float32([w / 2, h / 2])
    pts[:, 1] *= 1 + tilt * q[:, 0]
    a = angle * pi / 180
    pts = pts @ np.float32([[cos(a), sin(a)], [-sin(a), cos(a)]]) + np.float32([cx, cy])
    x, y, r, s = cv.boundingRect(pts)
    x2, y2 = min(x + r, W), min(y + s, H)
    x, y = max(0, x), max(0, y)
    if x >= x2 or y >= y2:
        return
    mat = cv.getPerspectiveTransform(
        (q + 1) * 0.5 * np.float32([src.shape[1] - 1, src.shape[0] - 1]), pts - np.float32([x, y])
    )
    if mask is None:
        mask = np.full(src.shape[:2], 255, "uint8")
    size = (x2 - x, y2 - y)
    paste(
        dst, cv.warpPerspective(src, mat, size, borderMode=1), x, y, cv.warpPerspective(mask, mat, size)
    )


@lru_cache(128)
def glyph(text, size, limit, face):
    path = (
        Path(__file__).parent
        / "fonts"
        / {
            "serif": "InstrumentSerif-400-italic.ttf",
            "condensed": "BebasNeue-400-normal.ttf",
            "pen": "Caveat-600-normal.ttf",
        }.get(face, "InterTight-800-normal.ttf")
    )
    f = ImageFont.truetype(str(path), size)
    x, y, r, b = f.getbbox(text)
    im = Image.new("L", (max(1, r - x + 2), max(1, b - y + 2)))
    ImageDraw.Draw(im).text((1 - x, 1 - y), text, font=f, fill=255)
    m = np.asarray(im)
    if im.width > limit:
        m = resize(m, limit, im.height * limit / im.width)
    return m


def label(f, text, x, y, size, col=PAPER, width=900, face="bold", bg=None):
    if not text:
        return
    g = glyph(str(text), size, width, face)
    h, w = g.shape
    if bg is not None:
        rounded(f, x - w // 2 - 22, y - h // 2 - 16, w + 44, h + 32, bg, 17)
    paste(f, solid(col, w, h), x - w / 2, y - h / 2, g)


def rounded(f, x, y, w, h, c, r=26):
    x, y, w, h = map(round, (x, y, w, h))
    cv.rectangle(f, (x + r, y), (x + w - r, y + h), c, -1)
    cv.rectangle(f, (x, y + r), (x + w, y + h - r), c, -1)
    for xx in (x + r, x + w - r):
        for yy in (y + r, y + h - r):
            cv.circle(f, (xx, yy), r, c, -1, cv.LINE_AA)


def frames(path, n, alpha=False):
    cmd = ["ffmpeg", "-v", "error", "-threads", "2"]
    if alpha:
        cmd += ["-c:v", "libvpx-vp9"]
    fmt = "gray" if alpha else "bgr24"
    vf = "alphaextract,scale=1080:1920" if alpha else "scale=1080:1920:in_color_matrix=bt709"
    cmd += [
        "-i",
        str(path),
        "-an",
        "-vf",
        vf,
        "-frames:v",
        str(n),
        "-pix_fmt",
        fmt,
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as p:
        try:
            for _ in range(n):
                b = p.stdout.read(W * H * (1 if alpha else 3))
                if len(b) != W * H * (1 if alpha else 3):
                    raise RuntimeError("Short input or missing alpha in " + str(path))
                yield np.frombuffer(b, np.uint8).reshape((H, W) if alpha else (H, W, 3))
        finally:
            p.stdout.close()
            if p.wait():
                raise RuntimeError("Decode failed for " + str(path))


class Scene:
    def __init__(self, key, config):
        self.key = key
        self.words = config["words"]
        self.gold = tuple(reversed(config["accent_rgb"]))
        self.point = config.get("anchor")
        if self.point and (
            len(self.point) != 2 or not (0 <= self.point[0] < W and 0 <= self.point[1] < H)
        ):
            raise ValueError("anchor must be an [x, y] point inside the first 1080 by 1920 frame.")
        self.prev = None
        self.config = config
        self.eye = tuple(config.get("eyes") or (540, 746))
        self.face_width = max(135, min(650, config.get("face_width") or 253))
        self.device = None
        self.cache = {}
        self.slot_frame = -1
        self.media = []
        for path in sorted(Path("media").glob("*")):
            if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                with Image.open(path) as im:
                    self.media.append(
                        np.asarray(ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (540, 960)))[
                            :, :, ::-1
                        ].copy()
                    )
                if len(self.media) == 24:
                    break
        self.stills = []
        self.intensity = float(config.get("strength", 1))
        if not 0 < self.intensity <= 1:
            raise ValueError("strength must be in (0,1]")
        if self.point:
            self.point = tuple(map(float, self.point))

    def shot(self, i):
        pool = self.media or self.stills
        return pool[i % len(pool)]

    def follow(self, f):
        gray = cv.cvtColor(f, cv.COLOR_BGR2GRAY)
        if self.prev is None:
            if self.point is None:
                self.point = (540.0, 760.0)
                if self.key == "eye-lock" and hasattr(cv, "CascadeClassifier"):
                    face = cv.CascadeClassifier(
                        cv.data.haarcascades + "haarcascade_frontalface_default.xml"
                    )
                    found = face.detectMultiScale(resize(gray, 540, 960), 1.1, 5, minSize=(45, 45))
                    if len(found):
                        x, y, w, h = max(found, key=lambda r: r[2])
                        self.point = (float(2 * x + w), float(2 * y + 0.81 * h))
                    else:
                        print("CHECK eye location. Set anchor in build.py if the face is off centre.")
                else:
                    print("CHECK the tracking anchor. Set anchor in build.py to the first-frame point.")

        else:
            x, y = self.point
            pts = np.float32([[x + i, y + j] for i in (-30, 0, 30) for j in (-20, 0, 20)]).reshape(
                -1, 1, 2
            )
            nxt, ok, err = cv.calcOpticalFlowPyrLK(self.prev, gray, pts, None, winSize=(39, 39))
            valid = (ok[:, 0] > 0) & (err[:, 0] < 38)
            if valid.sum() >= 3:
                dx, dy = np.median((nxt - pts)[valid, 0], axis=0)
                self.point = (float(np.clip(x + dx, 0, W - 1)), float(np.clip(y + dy, 0, H - 1)))
        self.prev = gray
        return tuple(round(x) for x in self.point)

    def portrait(self, f, scale=1.4, level=744, shift=0):
        x, y = self.eye
        z = max(1.0, min(scale, 350 / self.face_width + 0.2))
        dx = shift + 540 - x
        dy = level - y
        # Constrain a virtual camera to the recorded picture.
        dx = min((z - 1) * x, max(-(W - x) * (z - 1), dx))
        dy = min((z - 1) * y, max(-(H - y) * (z - 1), dy))
        return camera(f, z, x, y, dx, dy)

    def render(self, f, m, t):
        self.slot_frame += 1
        if self.key in ("tracked-label", "eye-lock"):
            self.follow(f)
        # Preserve the plain endpoints but avoid a long double image on camera moves.
        ease = (
            0.085
            if self.key not in ("set-change", "particle-build", "window-light", "cloud-sync")
            else 0.16
        )
        amount = ramp(t, 0, ease) * ramp(t, 1, 1 - ease) * self.intensity
        if not amount:
            return f
        # Bring wide takes closer, leaving title headroom on portraits and tight shots.
        if self.key in (
            "depth-captions",
            "prompt-to-edit",
            "side-by-side",
            "hook-rewrite",
            "prompt-pull",
            "set-change",
            "type-tunnel",
            "whiteboard",
            "clip-orbit",
            "cloud-sync",
            "cutout-type",
            "window-light",
            "grade-slider",
            "liquid-lens",
            "shortcut-keys",
            "frame-break-social",
        ):
            z = 1.26 + 0.12 * ramp(t, 0.07, 0.43) - 0.15 * ramp(t, 0.58, 0.99)
            if self.key in ("whiteboard", "cutout-type"):
                z = 1.22
            if self.key == "frame-break-social":
                z = 1.44
            f = self.portrait(f, z, 780)
            if m is not None:
                m = self.portrait(m, z, 780)
        out = getattr(self, self.key.replace("-", "_"))(f, m, t)
        return mix(f, out, amount)
