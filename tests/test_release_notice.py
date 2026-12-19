"""Test the actual check path with an isolated cache and no network or installation."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import ExitStack
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'video-studio' / 'skills' / 'video-studio' / 'scripts'
spec = importlib.util.spec_from_file_location('studio_notice_updater', SRC / 'update.py')
U = importlib.util.module_from_spec(spec)
spec.loader.exec_module(U)
CODEX = hasattr(U, 'codex_program')
MANIFEST = ROOT / 'video-studio' / ('plugin.json' if CODEX else '.claude-plugin/plugin.json')
VERSION = json.loads(MANIFEST.read_text(encoding='utf-8'))['version']
NOTE = json.loads((ROOT / 'whats-new.json').read_text(encoding='utf-8'))[VERSION]


class ReleaseNotice(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.state = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.latest = stack.enter_context(patch.object(U, 'newest', return_value=(VERSION, NOTE)))
        if CODEX:
            stack.enter_context(patch.object(U, 'codex_program', return_value='codex'))
            stack.enter_context(patch.object(U, 'installed_entry', return_value={'installed': True}))
            self.version = stack.enter_context(patch.object(U, 'installed_version'))
        else:
            self.version = stack.enter_context(patch.object(U, 'installed'))

    def installed(self, version):
        self.version.return_value = version if CODEX else (version, 'creator-studio', 'marketplace')

    def test_older_customer_gets_release_summary_before_install(self):
        self.installed('2.7.1')
        live = U.check(self.state)
        self.assertTrue(live.startswith('STATUS update AVAILABLE'))
        self.assertIn(VERSION, live)
        self.assertIn(NOTE, live)
        self.assertIn('Want me to install it?', live)
        self.assertEqual(U.check(self.state), live)
        self.assertEqual(self.latest.call_count, 1)

    def test_current_customer_no_install_offer_once_on_first_use(self):
        self.installed(VERSION)
        self.assertIn('update NONE', U.check(self.state))
        welcome = U.release_notice.first_use(self.state)
        self.assertIn(VERSION, welcome)
        self.assertIn(NOTE, welcome)
        self.assertNotIn('Want me to install', welcome)
        self.assertIsNone(U.release_notice.first_use(self.state))

    def test_future_notice_uses_live_note(self):
        self.installed(VERSION)
        self.latest.return_value = ('999.0.0', 'New crop controls.\nPresets are saved.')
        text = U.check(self.state)
        self.assertIn('New crop controls. Presets are saved.', text)
        self.assertNotIn(NOTE, text)
        self.assertNotIn('\n', text)

    def test_empty_notes_do_not_claim_fixes(self):
        self.installed('1.0.0')
        self.latest.return_value = (VERSION, '')
        result = U.check(self.state)
        self.assertIn('portal', result)
        self.assertNotIn('with fixes', result)
