# Phone Dive

Fly through a phone screen into the shot. This is effect 17 in the 33-effects Reel and picker entry 63.

1. Run the Studio footage check and `setup.py --fx phone-dive`. No cutout required.
2. Make a slot with `fx_new.py phone-dive --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Check the caption area.

For a physical phone, inspect the first sharp frame where all four corners of the display are visible. Set `screen` in CLIP to a dictionary containing `frame`, `end` and `corners`. Frames are zero-based and relative to this slot. Corners are four [x, y] pairs in the 1080 × 1920 frame, clockwise from the display's upper left as held. Measure the glass inside the bezel. Set end near 85% of the slot, before the phone turns away. The renderer tracks the display from that frame, shows a push into an earlier frame from the take and returns to the live shot. Inspect the track at full speed. For a lost track, use a steadier moment or shorten it. Leave screen as None only for the floating mockup on footage without a physical phone.
