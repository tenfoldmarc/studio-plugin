# Frame Dive

Push through a moving picture on the wall into the live shot. This is effect 03 in the 33-effects Reel and picker entry 49.

1. Run the Studio footage check and `setup.py --fx frame-dive`. No cutout required.
2. Make a slot with `fx_new.py frame-dive --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Check the caption area.

For a wall frame set frame_center to its [x, y] centre on the first frame. Otherwise the plugin places a picture frame above the speaker. Use a steady shot with headroom.
