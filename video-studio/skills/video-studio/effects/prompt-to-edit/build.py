"""Prompt to Edit · Reel 08. Edit the settings in the project slot."""
from reel_effects import build

CLIP = {'words': ['Make it noir'], 'accent_rgb': [255, 222, 90], 'strength': 1.0, 'anchor': None}

if __name__ == '__main__':
    build(CLIP)
