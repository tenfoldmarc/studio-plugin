# Type Tunnel

Build a moving tunnel of words around the speaker. This is effect 19 in the 33-effects Reel and picker entry 65.

1. Run the Studio footage check and `setup.py --fx type-tunnel`. Enable setup.py --matting for a clean subject layer.
2. Make a slot with `fx_new.py type-tunnel --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Check the subject edge.
- Replace the example text in words, preserving the order and number of fields. Check the lettering at phone size.
