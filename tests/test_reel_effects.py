"""Picker, metadata, optional render and slot invariants for the effects from the Reel."""

import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

SK = Path(__file__).resolve().parents[1] / "video-studio/skills/video-studio"
spec = importlib.util.spec_from_file_location("picker_check", SK / "picker/serve.py")
picker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(picker)
all_fx = json.loads((SK / "effects/index.json").read_text(encoding="utf8"))["effects"]
added = all_fx[46:79]


class ReelEffects(unittest.TestCase):
    def test_catalog_and_picks(self):
        catalog = picker.build_catalog()
        keys = [e["key"] for e in catalog["effects"]]
        self.assertEqual(keys, [e["key"] for e in all_fx])
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(added), 33)
        self.assertEqual(keys[4], "frame-break")
        self.assertEqual(keys[61], "frame-break-social")
        chosen = keys[46:79]
        result, error = picker.check_picks(
            dict(mode="custom", captionStyle="none", effects=chosen), catalog
        )
        self.assertIsNone(error)
        self.assertEqual(chosen, result["effects"])

    def test_slot_files(self):
        for number, e in enumerate(added, 47):
            with self.subTest(effect=e["key"]):
                key = e["key"]
                d = SK / "effects" / key
                self.assertEqual(e["n"], number)
                self.assertEqual(e["status"], "ready")
                meta = json.loads((d / "slot.json").read_text(encoding="utf8"))
                self.assertEqual(meta["key"], key)
                self.assertEqual(meta["renderer"], "reel_effects")
                self.assertEqual(meta["cutout"] == "layer", e["cutout"] == "clean")
                for path in (
                    d / "build.py",
                    d / "effect.md",
                    SK / f"picker/previews/effects/{key}.mp4",
                    SK / f"picker/previews/posters/effects/{key}.jpg",
                ):
                    self.assertGreater(path.stat().st_size, 100)
                self.assertFalse(list(d.rglob("*.mp4")))

    @unittest.skipUnless(
        os.environ.get("STUDIO_TEST_REEL_EFFECTS") == "1", "Requires OpenCV, NumPy and Pillow"
    )
    def test_render_on_synthetic_input(self):
        import numpy as np
        import runpy

        sys.path.insert(0, str(SK / "scripts"))
        from reel_effects import Effect

        try:
            rng = np.random.default_rng(42)
            a = rng.integers(0, 255, (1920, 1080, 3), dtype=np.uint8)
            mask = np.zeros(a.shape[:2], np.uint8)
            mask[525:, 280:800] = 255
            for e in added:
                key = e["key"]
                with self.subTest(effect=key):
                    config = runpy.run_path(str(SK / "effects" / key / "build.py"))["CLIP"]
                    config["anchor"] = [540, 735]
                    scene = Effect(key, config)
                    scene.stills = [a[::4, ::4].copy()]
                    self.assertTrue(np.array_equal(scene.render(a, mask, 0), a))
                    result = scene.render(a, mask, 0.47)
                    self.assertEqual(a.shape, result.shape)
                    self.assertEqual(result.dtype, a.dtype)
                    self.assertFalse(np.array_equal(a, result))
                    self.assertTrue(np.array_equal(scene.render(a, mask, 1), a))
        finally:
            sys.path.pop(0)
