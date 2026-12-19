# Shortcut Keys

Press two animated shortcut keys to toggle a before and after. This is effect 33 in the 33-effects Reel and picker entry 79.

1. Run the Studio footage check and `setup.py --fx shortcut-keys`. No cutout required.
2. Make a slot with `fx_new.py shortcut-keys --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Check the caption area.
- Replace the example text in words, preserving the order and number of fields. Check the lettering at phone size.
- Use the correct key names and action for the platform shown.

The first key defaults to Command on macOS and Ctrl elsewhere. Edit it to match the application on screen.
