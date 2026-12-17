# BuildThisPlease iOS SDK agent entrypoint

- Stay within the authorized scope. Inspect Git status and preserve unrelated work. Local verification is not authority to push, merge, submit, deploy or change production.
- Public SDK; private Brain and production access are not prerequisites. Keep App Attest, TLS and exact approved setup-draft boundaries. The [integration runbook](docs/agent-workflows.md#before-editing-a-host-app) applies before editing a host app.
- Public contributors can work from the issue and repository alone. The [maintainer workflow](docs/agent-workflows.md) records the separate BuildThisPlease closeout exception; it is not public-contributor guidance.
- For maintainers creating new Triage tickets, leave Version and any version-derived release parent unset unless explicitly requested.
- Open the [task runbook](docs/agent-workflows.md) for applicable setup, engineering conventions, verification and issue delivery; docs-only changes need focused content and link checks, not an app build. Report tested source, results and omissions separately from release state.
- Build-only work does not boot a simulator. For any local boot use the [repository simulator wrapper](docs/simulators.md), target its exact task lease and retain required services. Use isolated previews only for visual checks, not integration or release evidence.
- For substantial iOS UI or feature changes use [keinois-ios-visual-review](.agents/skills/keinois-ios-visual-review/SKILL.md). Small fixes use focused verification.
