#!/usr/bin/env python3
"""Build or capture the Debug Example's isolated mock feedback screen."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from simulator import POLICY, ROOT, fixture_app_valid, validate_lease


BUNDLE = 'com.buildthisplease.example'
GUARD = json.loads(POLICY.read_text())['launch_guard']
PROJECT = ROOT / 'Examples/BuildThisPleaseExample/BuildThisPleaseExample.xcodeproj'


def capture(output):
    validate_lease()
    fixture = os.environ.get('SIMSLIM_FIXTURE_APP')
    if (os.environ.get('SIMSLIM_BUILDTHISPLEASE_MOCK_PREVIEW') != '1'
            or not fixture_app_valid(fixture, GUARD)):
        raise RuntimeError('A leased, verified Debug example fixture is required')
    udid = os.environ['SIMSLIM_UDID']
    # --feedback-preview forces the mock client before any integration is initialized.
    launch = ['/usr/bin/xcrun', 'simctl', 'launch', '--terminate-running-process',
              udid, BUNDLE, '--feedback-preview']
    for attempt in range(3):
        try:
            subprocess.run(launch, check=True, timeout=25)
            break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(2)
    time.sleep(5)
    processes = subprocess.check_output(
        ['/usr/bin/xcrun', 'simctl', 'spawn', udid, 'launchctl', 'list'], text=True, timeout=15)
    if not re.search(r'^\d+\s+\S+\s+\S*' + re.escape(BUNDLE) + r'\b', processes, re.M):
        raise RuntimeError('The mock example is not running')
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['/usr/bin/xcrun', 'simctl', 'io', udid, 'screenshot', str(output)],
                   check=True, timeout=20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--task', default=os.environ.get('KEINOIS_IOS_TASK_ID'))
    parser.add_argument('--mode', choices=('auto', 'stock'), default='auto')
    parser.add_argument('--app-path', type=Path)
    parser.add_argument('--derived-data', type=Path, default=ROOT / '.build/visual-smoke')
    parser.add_argument('--output', type=Path, default=ROOT / '.build/visual-smoke/mock-feedback.png')
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--capture-child', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.capture_child:
        capture(args.output.resolve())
        return 0
    if not args.task and not args.build_only:
        parser.error('--task or KEINOIS_IOS_TASK_ID is required for capture')
    if args.app_path and args.build_only:
        parser.error('--build-only cannot be combined with --app-path')
    app = args.app_path
    if not app:
        derived = args.derived_data.resolve()
        subprocess.run(['/usr/bin/xcrun', 'xcodebuild', '-project', str(PROJECT), '-scheme',
                        'BuildThisPleaseExample', '-configuration', 'Debug', '-destination',
                        'generic/platform=iOS Simulator', '-derivedDataPath', str(derived),
                        '-jobs', '3', 'CODE_SIGNING_ALLOWED=NO', 'ONLY_ACTIVE_ARCH=YES', 'build'], check=True)
        app = derived / 'Build/Products/Debug-iphonesimulator/BuildThisPleaseExample.app'
    if not fixture_app_valid(app, GUARD):
        raise RuntimeError('Not a verified Debug simulator example: ' + str(app))
    if args.build_only:
        print(app.resolve())
        return 0
    return subprocess.call([sys.executable, '-B', str(ROOT / 'scripts/simulator.py'), '--task',
                            args.task, '--mode', args.mode, '--features', 'mock-visual', '--fixture-app',
                            str(app.resolve()), '--', sys.executable, '-B', str(Path(__file__).resolve()),
                            '--capture-child', '--output', str(args.output.resolve())])


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        print(f'Example visual smoke stopped: {error}', file=sys.stderr)
        sys.exit(1)
