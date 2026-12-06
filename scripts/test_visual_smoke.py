import contextlib
import io
import json
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch

import simulator
import visual_smoke


class VisualSmokeTests(unittest.TestCase):
    def make_fixture(self, folder):
        app = Path(folder) / 'Example.app'
        app.mkdir()
        (app / 'Info.plist').write_bytes(plistlib.dumps({
            'CFBundleIdentifier': 'com.buildthisplease.example',
            'CFBundleSupportedPlatforms': ['iPhoneSimulator'],
            'CFBundleExecutable': 'Example',
        }))
        (app / 'Example').write_bytes(b'launcher stub')
        (app / 'Example.debug.dylib').write_bytes(b'--feedback-preview --ui-testing')
        return app

    def test_minimal_requires_a_debug_example_and_only_the_mock_visual_feature(self):
        config = json.loads(simulator.POLICY.read_text())
        with tempfile.TemporaryDirectory() as folder, patch.object(simulator, 'pinned_binary_valid', return_value=True):
            app = self.make_fixture(folder)
            def mode(features, fixture=app, requested='auto'):
                return simulator.choose_mode(requested, features, Path('simslim'), config, fixture)[0]
            self.assertEqual(mode(['mock-visual']), 'minimal')
            self.assertEqual(mode(['mock-visual'], None), 'stock')
            self.assertEqual(mode(['mock-ui']), 'stock')
            self.assertEqual(mode(['mock-visual', 'app-attest']), 'stock')
            self.assertEqual(mode(['mock-visual'], requested='stock'), 'stock')
            self.assertEqual(mode(['mock-visual'], requested='app'), 'stock')
            (app / 'Example.debug.dylib').unlink()
            self.assertEqual(mode(['mock-visual']), 'stock')

    def test_arbitrary_child_cannot_use_verified_minimal_profile(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(simulator, 'pinned_binary_valid', return_value=True):
            app = self.make_fixture(folder)
            with patch.object(sys, 'argv', ['simulator.py', '--task', 'btp-test', '--features', ' mock-visual ',
                                            '--fixture-app', str(app), '--', '/usr/bin/true']):
                with self.assertRaisesRegex(RuntimeError, 'visual_smoke.py'):
                    simulator.main()

    def test_build_only_never_acquires_a_slot(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(sys, 'argv', ['visual_smoke.py', '--build-only', '--derived-data', folder]), \
                patch.object(visual_smoke, 'fixture_app_valid', return_value=True), \
                patch.object(visual_smoke.subprocess, 'run') as build, \
                patch.object(visual_smoke.subprocess, 'call') as pool, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(visual_smoke.main(), 0)
        self.assertIn('generic/platform=iOS Simulator', build.call_args.args[0])
        pool.assert_not_called()

    def test_existing_example_is_captured_through_the_shared_pool(self):
        with tempfile.TemporaryDirectory() as folder:
            app = self.make_fixture(folder)
            with patch.object(sys, 'argv', ['visual_smoke.py', '--task', 'btp-test', '--app-path', str(app)]), \
                    patch.object(visual_smoke.subprocess, 'run') as build, \
                    patch.object(visual_smoke.subprocess, 'call', return_value=0) as pool:
                self.assertEqual(visual_smoke.main(), 0)
            build.assert_not_called()
        command = pool.call_args.args[0]
        self.assertEqual(command[command.index('--features') + 1], 'mock-visual')
        self.assertIn('--capture-child', command)


if __name__ == '__main__':
    unittest.main()
