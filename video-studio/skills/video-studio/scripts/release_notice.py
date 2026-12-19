"""Buyer-facing text for Studio releases. No network or installation side effects."""
import json
from pathlib import Path
import re


def available(current, latest, note):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', str(latest)):
        raise ValueError('Invalid version in release feed')
    # Keep each notice on one line, including when a release has a long changelog.
    text = ' '.join(note.split()) if isinstance(note, str) else ''
    if len(text) > 200:
        text = text[:196].rsplit(' ', 1)[0].rstrip('.,') + '...'
    if not text:
        text = 'You can see the release details in Updates in your Creator Studio portal.'
    elif not text.endswith(('.', '!', '?')):
        text += '.'
    return (f'STATUS update AVAILABLE Creator Studio {current} -> {latest}. '
            f'Creator Studio {latest} is available. {text} Want me to install it?')


def first_use(state):
    """Announce a newly installed version once, even after an older updater or an offline start."""
    try:
        scripts = Path(__file__).resolve().parent
        root = scripts.parents[2]
        manifest = root / 'plugin.json'
        if not manifest.exists():
            manifest = root / '.claude-plugin' / 'plugin.json'
        version = json.loads(manifest.read_text(encoding='utf-8'))['version']
        notes = json.loads((scripts / 'release.json').read_text(encoding='utf-8'))
        text = notes.get(version)
        if not text or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version):
            return None
        flag = Path(state) / ('creator-studio-news-' + version + '.seen')
        flag.parent.mkdir(parents=True, exist_ok=True)
        flag.touch(exist_ok=False)
        return f'STATUS release NEW Creator Studio {version} is installed. {text}'
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
