# Tracked Label

Attach a moving callout to a feature in the shot. This is effect 32 in the 33-effects Reel and picker entry 78.

1. Run the Studio footage check and `setup.py --fx tracked-label`. No cutout required.
2. Make a slot with `fx_new.py tracked-label --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Set the starting point in the CLIP block and inspect tracking.
- Replace the example text in words, preserving the order and number of fields. Check the lettering at phone size.
- Set anchor to [x, y] on a visible detail in the first 1080 × 1920 frame. Avoid faces. Watch for drift or occlusion.
