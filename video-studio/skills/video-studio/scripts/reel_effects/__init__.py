"""Render a Studio effect slot directly to a muted, frame-exact H.264 layer."""

import json
import os
import subprocess as sp
from pathlib import Path
from urllib.parse import quote

import cv2 as cv
import numpy as np

from .core import frames, resize
from .gallery import Gallery
from .graphics import Graphics
from .portrait import Portrait
from .transitions import Transitions


class Effect(Gallery, Graphics, Portrait, Transitions):
    pass


def build(config):
    slot = Path.cwd()
    info = json.loads(Path("clip.json").read_text(encoding="utf-8"))
    meta = json.loads(Path("slot.json").read_text(encoding="utf-8"))
    n = int(info["frames"])
    key = info["key"]
    if key != meta["key"] or n < 15:
        raise ValueError("Check slot identity and length (15 frames minimum)")
    if info.get("project"):
        layout = Path(info["project"]) / "layout.json"
        if layout.exists():
            head = json.loads(layout.read_text(encoding="utf-8")).get("head") or {}
            if all(isinstance(head.get(k), (int, float)) for k in ("cx", "top", "chin")):
                config.setdefault("eyes", [head["cx"], 0.45 * head["top"] + 0.55 * head["chin"]])
                config.setdefault("face_width", head.get("width"))
                if key == "eye-lock" and not config.get("anchor"):
                    config["anchor"] = config["eyes"]
    fx = Effect(key, config)
    src = Path("assets/aroll.mp4")
    matte = Path("assets/subject.webm")
    use_mask = meta["cutout"] == "layer"
    if use_mask and not matte.exists():
        raise FileNotFoundError("Rebuild this slot with the Studio clean cutout enabled")
    if not fx.media and key in (
        "video-mosaic",
        "batch-multiply",
        "red-thread",
        "camera-roll",
        "film-rush",
        "channel-surf",
        "clip-orbit",
        "cloud-sync",
    ):
        samples = set(np.linspace(0, n - 1, 12, dtype=int))
        for j, a in enumerate(frames(src, n)):
            if j in samples:
                fx.stills.append(resize(a, 270, 480))
    if fx.stills and not fx.media:
        from .art import contact_prints

        fx.stills = contact_prints(fx.stills, fx.gold)
    if key == "phone-dive" and config.get("screen"):
        from .screen import track

        fx.device = track(src, n, config["screen"])
    out = Path("renders") / (slot.name + ".mp4")
    temp = out.with_suffix(".tmp.mp4")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        "1080x1920",
        "-pix_fmt",
        "bgr24",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    labels = set(np.linspace(0, n - 1, 8, dtype=int))
    sheet = []
    masks = frames(matte, n, True) if use_mask else None
    with sp.Popen(cmd, stdin=sp.PIPE) as enc:
        try:
            for i, frame in enumerate(frames(src, n)):
                mask = next(masks) if use_mask else None
                if use_mask and i in labels and (mask.max() < 64 or mask.min() > 223):
                    raise ValueError("Empty or opaque foreground. Inspect the Studio cutout.")
                b = fx.render(frame, mask, i / (n - 1))
                if b.shape != frame.shape or b.dtype != np.uint8:
                    raise ValueError("Invalid output frame")
                if i in labels:
                    sheet.append(resize(b, 225, 400))
                enc.stdin.write(b.tobytes())
        finally:
            enc.stdin.close()
            if masks is not None:
                masks.close()
        if enc.wait():
            raise RuntimeError("Encoder failed")
    actual = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            str(temp),
        ]
    ).strip()
    if int(actual) != n:
        raise ValueError("Unexpected frame count")
    cv.imencode(".jpg", np.vstack([np.hstack(sheet[:4]), np.hstack(sheet[4:])]))[1].tofile(
        "work/check.jpg"
    )
    page = (
        '<!doctype html><meta charset="utf-8"><title>Slot preview</title><video controls muted playsinline style="height:95vh" src="'
        + quote(out.as_posix())
        + '"></video>'
    )
    Path("index.html").write_text(page, encoding="utf-8")
    temp.replace(out)
    os.utime(out, None)
    print(f"{out} ready, {n} frames. Inspect work/check.jpg before adding the slot.")
