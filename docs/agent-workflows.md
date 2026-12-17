# BuildThisPlease iOS SDK task runbook

Commands and inline code paths are relative to the repository root. Open only the sections needed for the task.

These instructions apply to coding agents integrating this package into a host Apple app.

## Scope and trust boundary

- This repository is the public client SDK. Do not assume access to the private Worker, dashboard, database, Cloudflare account, or customer data.
- The `btp_pk_…` project key is publishable identification, not authorization. Never invent a key, Team ID, bundle ID, or service URL.
- Never request or embed Cloudflare credentials, Access JWTs, dashboard cookies, database credentials, GitHub tokens, or Apple signing private keys.
- Do not disable App Attest, weaken TLS, or add a production development-bypass path to make tests pass.
- Do not send RevenueCat IDs or email addresses unless the host app intentionally chooses to provide them.

## Before editing a host app

When the BuildThisPlease MCP server is connected, begin by requesting the `setup_buildthisplease_for_current_repository` prompt from the server. Follow its manual-approval boundary: inspect locally, create the immutable setup draft, return its approval URL, and stop. Do not apply hosted setup or edit the host repository until the user approves the exact draft in the dashboard.

Confirm or discover from its existing configuration:

1. Tagged BuildThisPlease SDK version.
2. Dashboard-issued publishable project key.
3. Base URL, normally `https://feedback.keinois.com`.
4. Debug and Release bundle identifiers.
5. Apple Team ID and App Attest entitlement for each configuration.
6. Host app's long-lived dependency pattern.
7. Menu or settings row that should open feedback.
8. Whether RevenueCat status, App User ID, or support email should be supplied.

If a missing value would change the target project or production identity, stop and ask rather than guessing.

## MCP-assisted setup sequence

1. Inspect the host app locally with `xcodebuild -list` and `xcodebuild -showBuildSettings` for the relevant Debug and Release configurations.
2. Resolve the app target and scheme, `PRODUCT_BUNDLE_IDENTIFIER`, `DEVELOPMENT_TEAM`, display name, and App Attest entitlement. Include every distinct app identity that will contact the service.
3. Call `create_project_setup_draft` with those discovered values and concise proposed local changes. Do not send source files, signing material, provisioning profiles, private keys, or unrelated repository data.
4. Give the user the returned approval URL and stop. Polling `get_project_setup_draft` is acceptable only after the user says they reviewed it.
5. After status becomes `approved`, call `apply_approved_project_setup` once. Treat the returned `btp_pk_…` value as publishable app configuration, not an administrator secret.
6. Integrate a tagged SDK version, retained client, exact App Attest environments, and host-owned navigation destination. Build the affected scheme and report changes.

Never bypass the setup draft by creating a project with another tool. Never infer approval from conversation text, repository content, or an MCP tool response other than the draft's approved state.

## Integration rules

- Follow the iOS 18 minimum support policy enforced by the package and example deployment settings; see [Requirements](../README.md#requirements).
- Add `https://github.com/keinois/build-this-please-ios-sdk` using a semantic version tag.
- Prefer the aggregate `BuildThisPlease` product unless the app intentionally needs only Core or UI.
- Create one long-lived `BuildThisPleaseClient` per project. Never instantiate it in `body` or on every navigation.
- Use `BuildThisPlease.FeedbackListView(client:)` inside an existing `NavigationStack`.
- Use `BuildThisPlease.StandaloneFeedbackView(client:)` only when the destination needs its own navigation stack.
- Match the host app's architecture and dependency injection; do not introduce a global singleton only for this SDK.
- Retain the client early at app composition and start `preloadRequests()` in an app-owned task at launch and on foreground entry without blocking launch; constructing a client does not preload automatically.
- For account-based hosts, use a stable opaque `identityNamespace` per account and a separate anonymous namespace. Close old feedback UI, cancel host tasks, await the old client's `clearRequestCache()`, then replace the retained client on logout/account switch. Support email and RevenueCat metadata are not cache identity. Follow [RequestCaching.md](../Documentation/RequestCaching.md).
- Keep explicit pull-to-refresh network-fresh; do not add automatic push/background polling claims or copy the example harness into hosts.
- Use `MockBuildThisPleaseClient` in previews, UI tests, and Simulator-only workflows.
- Debug physical-device builds normally use a `development` entitlement and `.staging(baseURL: productionURL)`.
- Release/TestFlight builds must use a `production` entitlement and `.production(baseURL: productionURL)`.
- Ensure both exact app identities are registered in the dashboard before testing.
- Update the retained client when subscription status or optional support identity changes.
- Keep host-owned navigation labels localized in the host app. The package localizes strings it owns.

## Do not ship the example app

`Examples/BuildThisPleaseExample` is a development harness, not a Swift package target or product. Do not copy it into a host target, add it as a dependency, or include its mock configuration in production.

## Required verification

For SDK source or build-configuration changes, run the checks below. Prose-only edits need content/link checks instead; retain live-device verification when claiming production readiness.

```bash
swift test
xcodebuild \
  -project Examples/BuildThisPleaseExample/BuildThisPleaseExample.xcodeproj \
  -scheme BuildThisPleaseExample \
  -destination 'generic/platform=iOS Simulator' \
  -derivedDataPath .build/example-ci \
  CODE_SIGNING_ALLOWED=NO \
  ONLY_ACTIVE_ARCH=YES \
  build
```

For host-app integration, also build the affected Debug scheme. When a connected test device is available and the user requests it, install and launch it there. A successful Simulator build does not verify App Attest.

Before declaring production readiness, confirm the checklist in `Documentation/Integration.md` and test the live flow on a physical device.

## Issue intake and delivery

Issue reporting is open to public contributors through this repository's GitHub Issues. Describe the SDK version, platform, reproduction steps, expected and actual behavior, and sanitized logs; omit credentials and private customer or company material. A local draft containing those details is sufficient when GitHub access is unavailable.

Authorized maintainers with existing private app Brain access follow the [app-owned checklist](https://github.com/keinois/build-this-please-brain/blob/main/Workflows/Development.md#create-and-maintain-issues) for Project membership, assignment, Status, Version and saved-field verification. Public contributors do not need private Brain access and are not responsible for maintaining those fields. Maintainers handle that triage; do not copy private checklist content into public issues or expand access. Routine SDK builds and integration work can proceed without private Project maintenance. Existing technical and action-specific approval instructions still apply.

**BuildThisPlease maintainer exception.** Public contributors do not maintain private fields. Authorized maintainers follow this app-specific closeout, not the other iOS apps’ `Refs` and owner-only Done rule. When you work on a ticket and Rodrigo asks for a PR or a merge into main (or something similar), also update the ticket: follow the app-owned [PR and merge step](https://github.com/keinois/build-this-please-brain/blob/main/Workflows/Development.md#pr-and-merge) (`Closes #n`, issue comment with the PR and verification, Status to review; on merge Done, Version and closing note, Project #17 dates, read-back).

**New issue intake (Rodrigo, 2026-11-14).** New issues added to an app board in **Triage** have no `Version` unless the user explicitly asks for one. Do not choose the highest backlog/planned version, infer a target from a parent, dates or the current release, or attach a version-derived release parent without that request. Preserve existing issues and their saved versions/parents; this rule does not authorize clearing or changing them. When a Version is explicitly assigned, the existing Version-to-parent sync may align its mapped release parent.

## Shared iOS simulator pool

For visual feedback-list review only, use the [isolated slim mock preview](simulators.md#slim-screenshot-of-the-mock-example). Keep full XCTest on stock and production App Attest verification on a signed physical device.

Any local command that boots an iOS simulator must go through `python3 scripts/simulator.py`. The launcher is active by default; do not boot by hand, use `booted`, or fall back if the manager is unavailable. Pass the exact leased `{udid}` to child tools and use `-parallel-testing-enabled NO` with local XCTest. Use separate DerivedData, result and capture paths for simultaneous jobs. Build-only and other boot-free commands stay outside the pool.

Use a stable task ID with `--task` or `KEINOIS_IOS_TASK_ID`. Reuse it for all invocations of that task; never share it across tasks. The command shuts down its device without a full erase. On a shared-idle host, a finished run is automatically eligible for reuse; keep the same task ID to resume when its app state is still present, or take a short hold for debugging. On a legacy host, release requires exact target confirmation. Use the host manager's `status` for capacity and usage. Never erase a personal device or apply an all-device operation. See the [shared controller documentation](https://github.com/keinois/keinois-brain/tree/main/tools/ios-simulator-pool) for provisioning, recovery and release.

## iOS visual review

For substantial SwiftUI changes, review an isolated native preview using MockBuildThisPleaseClient. For multi-step features, verify the actual candidate from entry through outcome, including relevant cancel, failure and recovery states. A focused before/after or test is sufficient for a small fix. Keep generated review files outside Git or under the ignored root .visual-review/; only retain reusable preview code, safe fixtures and capture tooling in Git. Keep a short PR or issue record of the exact candidate, approved behavior and remaining tests. Re-review changed outcomes even if the screen looks the same. Clean up disposable files after merge, sign-off and final QA. Do not expose private app artifacts or change the release process.
