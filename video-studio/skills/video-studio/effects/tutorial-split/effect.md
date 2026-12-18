# Tutorial Split

Show a tutorial or screenshot above the speaker. This is effect 31 in the 33-effects Reel and picker entry 77.

1. Run the Studio footage check and `setup.py --fx tutorial-split`. No cutout required.
2. Make a slot with `fx_new.py tutorial-split --project "<project>" --from <start> --to <end>`.
3. Edit CLIP in the slot's build.py. The accent uses RGB values. Strength ranges from 0.01 to 1.
4. Run `fx_run.py "<slot>" build.py`. This renders directly. Inspect work/check.jpg and watch the slot, including both ends.
5. Run `fx_add.py "<project>" "<slot>"` and rebuild the reel. Check the final caption placement against the effect.

- Use a continuous 1.5 to 3 second shot. Check the caption area.
- Use --buyer-files with a folder of JPG, PNG or WebP stills for custom media. The first image supplies the backdrop or tutorial. Galleries use up to 24 images, or sample the shot by default.
- Replace the example text in words, preserving the order and number of fields. Check the lettering at phone size.
- The built-in example shows a vertical export. Supply a real screen crop if the buyer demonstrates a particular product.
