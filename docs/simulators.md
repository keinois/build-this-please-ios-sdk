# Local iOS simulator workflow

Build This Please uses the shared Keinois simulator pool for iOS execution, including Example UI tests. Swift package unit tests and generic iOS Simulator builds remain boot-free. The Example UI tests use mock data; do not treat them as live SDK or App Attest verification.

Use the stable task ID already assigned to your session. Normal runs use one of the host's standard pool iPhones. For a specific provisioned runtime and device pass both exact flags. Use the exact leased UUID for Xcode. The full mock XCTest suite remains on stock. Use the isolated visual smoke below for a lighter screenshot check. Use a task-specific DerivedData path.

```sh
python3 scripts/simulator.py --task "$KEINOIS_IOS_TASK_ID" --features mock-ui \
  -- /usr/bin/xcrun xcodebuild test \
  -project Examples/BuildThisPleaseExample/BuildThisPleaseExample.xcodeproj \
  -scheme BuildThisPleaseExample \
  -destination 'platform=iOS Simulator,id={udid}' \
  -parallel-testing-enabled NO -derivedDataPath "$TASK_DERIVED_DATA"
```

The job ending pauses the device; its app data is preserved. Start the next run with the same task ID to resume. Do not erase, create, or boot outside the shared manager. Read the [shared flow](https://github.com/keinois/keinois-brain/tree/main/tools/ios-simulator-pool) for a release after the task ends, reset confirmation, and recovery.

### Slim screenshot of the mock example

For a quick feedback-list screenshot, this command builds the Debug example
at a generic iOS simulator destination before taking a shared slot, then
requests the reviewed minimal profile and launches only the existing
`--feedback-preview` with locally seeded mock data. It doesn't sign in,
contact live Build This Please, or exercise App Attest. The screenshot is not
a substitute for XCTest or production checks.

```sh
python3 scripts/visual_smoke.py --task btp-feedback-review --output /tmp/mock-feedback.png
python3 scripts/visual_smoke.py --build-only
# Or pass --app-path to reuse the verified Debug simulator build.
```

The pool reports the verified actual mode. Use `--mode stock` to compare the
same preview on a full simulator. Unknown features, non-fixture builds, broad
tests, and live integrations may not opt into this slim profile.

### Host-specific capacity and idle reuse

The shared controller is the source of truth for host limits. On the M5 it uses
three standard iPhones by default, with an iPad and iPhone Duo available by
explicit runtime and type selection (iOS/iPadOS 27.2). The M5 allows three
booted devices total. The M1 keeps its existing configuration and two-boot
limit. Never boot around a host limit.

On the M5, a verified-idle slot is reusable without full-device erase; continue
to use a stable, app-prefixed task ID. A resumed task prefers its prior device
when its app state remains there. A fresh task uninstalls only this app's known
bundle(s) before preparation. This cleans its ordinary application container,
not shared or system data; use an isolated fixture for keychain, app-group,
widget or system-state tests. For a short debugging hold, see the shared
controller's `hold --help`. Active and uncertain slots cannot be reassigned.
