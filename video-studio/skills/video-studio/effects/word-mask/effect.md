# Word Mask

Reveal the clip through oversized letter shapes. This is effect 15 in the 33-effects Reel and picker entry 61.

1. Run the Studio footage check and `setup.py --fx word-mask`. No cutout required.
2. Make a slot with `fx_new.py word-mask --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Check the caption area.
- Replace the example text in words, preserving the order and number of fields. Check the lettering at phone size.

The TIP setting uses a broad centre opening aligned with the face. Keep a custom word short and check that its letters reveal the subject. The headline and the word are independent.
