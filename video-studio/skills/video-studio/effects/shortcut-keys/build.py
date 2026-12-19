"""Shortcut Keys · Reel 33. Edit the settings in the project slot."""
import sys
from reel_effects import build

CLIP = {'words': ['Command' if sys.platform == 'darwin' else 'Ctrl', 'Z', 'Undo'], 'accent_rgb': [255, 222, 90], 'strength': 1.0, 'anchor': None}

if __name__ == '__main__':
    build(CLIP)
