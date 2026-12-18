# Clip Orbit

Move miniature clips in front of and behind the speaker. This is effect 25 in the 33-effects Reel and picker entry 71.

1. Run the Studio footage check and `setup.py --fx clip-orbit`. Enable setup.py --matting for a clean subject layer.
2. Make a slot with `fx_new.py clip-orbit --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Check the subject edge.
- Use --buyer-files with a folder of JPG, PNG or WebP stills for custom media. The first image supplies the backdrop or tutorial. Galleries use up to 24 images, or sample the shot by default.
