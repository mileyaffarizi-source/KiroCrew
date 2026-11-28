# Fork Workflow and Automation Audit

**Audit scope:** GitHub Actions workflow inventory and representative security, build and release workflows on the current repository baseline.

## Executive conclusion

The upstream repository already has a mature automation estate. It includes CI, Fast Gate, CodeQL, dependency-license review, dependency vulnerability scanning, desktop builds, packaging, release workflows, PR hygiene and specialized fork guards.

Do not add a second CodeQL, Dependabot, dependency review or changelog generator merely to make the fork look “enterprise”. The immediate job is to separate:
1. ordinary CI that should run on the maintained fork;
2. trusted security automation that must be adapted to this repository's permissions and resources;
3. release/publish automation that must be opt-in until the project owns its feeds and signing material;
4. upstream-only organization automation that must never be treated as available in the fork.

## Verified workflow observations

| Workflow | Observed behavior | Fork disposition |
|---|---|---|
| \`.github/workflows/codeql.yml\` | Pull requests, main pushes, weekly schedule and workflow dispatch. Its runner selection includes an upstream repository check and falls back to \`ubuntu-latest\` outside upstream. | Retain and run on fork; verify CodeQL advanced setup is enabled for this repository and the runner requirements fit hosted runners. |
| \`.github/workflows/dependency-review.yml\` | Pull-request license gate with read-only dependency graph access and PR summary permissions. Its large-runner route is explicitly upstream-only, with hosted fallback. | Retain; verify dependency graph is enabled and the allowlist is appropriate for the fork's Apache distribution. |
| \`.github/workflows/dependency-vulnerability.yml\` | Reusable audit plus schedule/dispatch; upstream runner group is conditional and fork path uses hosted runner. | Retain; inspect reusable callers and ensure no fork path assumes upstream organization groups or private action caches. |
| \`.github/workflows/build-desktop.yml\` | Reusable desktop build and hosted runner fallback for forks. | Retain as a build lane; run a real fork package build before declaring support. |
| \`.github/workflows/publish-docker.yml\` | Publishes to GHCR using the workflow token; documentation says fork images go to the fork owner's namespace. | Keep reusable, but release/nightly callers must be gated by an explicit fork-release opt-in. |
| \`.github/workflows/release.yml\` | Tag-triggered release pipeline (\`v*\`) coordinating CLI, Docker, Linux, Windows and signed desktop lanes. | Treat as production-sensitive; do not tag a release until feeds, signing credentials and artifact owners are migrated. |
| \`.github/workflows/fork-workflow-guard.yml\` | Advisory trusted-context check for fork PRs changing \`.github/**\`; workflow comments explain the actual enforcement also depends on repository approval settings and other trusted gates. | Review whether guard behavior still matches this repo's fork status and rulesets; do not mistake advisory for a required check. |
| \`.github/workflows/fork-internal-content-scan.yml\` | Privileged \`workflow_run\` lane uses OIDC and a trusted external ruleset bundle; never checks out or executes fork code. | Do not assume it can run in this independently owned repository. Disable or replace only after threat-model review; never remove the content scan without an equivalent. |

## Existing non-overlapping controls to keep

- CodeQL code scanning.
- Dependency license review.
- Dependency vulnerability audit.
- Existing test/build/desktop packaging workflows.
- Dependabot configuration.
- PR policy/hygiene and review checks where they do not require upstream services.
- Existing secret scanning / semgrep / workflow guard checks, after verifying ownership and credentials.

## Fork-only hazards to inventory before a release

1. **Update feeds and installer metadata:** the desktop package currently names upstream \`crew.kiro.dev\` update feeds. Fork installers must not fetch or publish there.
2. **Release credentials:** AWS signing, notarization, CDN and organization runner secrets may be absent or point to upstream infrastructure. Absence is not a reason to weaken signing or ship unsigned production updates.
3. **Scheduled workflows:** nightly and scheduled failure-watch jobs may assume repository variables, private runners, artifacts or issues that are unavailable because GitHub Issues is disabled here.
4. **Trusted \`workflow_run\` jobs:** verify that privileged workflows never check out or execute untrusted PR content.
5. **GitHub App permissions:** a workflow can require \`checks:write\`, OIDC or PR write permissions that are not granted to this repository's GitHub App or Actions settings.
6. **External action pinning:** keep immutable action commit SHAs; don't relax supply-chain pinning as part of rebranding.
7. **Issue automation:** workflows that open/label issues are currently incompatible with this repository's disabled Issues feature; either enable Issues or explicitly disable/fallback those workflows.
8. **Artifacts and attestations:** verify artifact retention, provenance subjects, repository identity and GHCR package ownership before any published release.
9. **CodeBuild/larger runners:** all upstream runner groups and AWS CodeBuild paths must remain strictly conditional on the exact upstream repository identity.
10. **Telemetry and release metadata:** remove upstream-only destinations only after a project-owned alternative is specified.

## Measured fork execution blockers — 2026-11-29

The following items were observed on open Stage 1/Stage 2 pull requests in this fork. They are configuration/runner failures, not evidence that the underlying code is correct or incorrect.

| Surface | Measured behavior | Required action |
|---|---|---|
| Privileged AI review lanes (`claude-review.yml`, `codex-review.yml`, Design, UX, First Principles, and the `fork-*` Stage-2 lanes) | Jobs targeting the upstream `kirocrew-runners` group completed before receiving a runner (`runner_id: 0`, no steps). | Provision the intended private hardened runner group for this repository, or separately design/review an equivalent trusted runner. Do not switch these privileged jobs to a generic hosted runner merely to obtain a green check: they use AWS OIDC and the reviewer isolation/egress boundary. |
| Bedrock-backed review and security-scope lanes | `configure-aws-credentials` could not load credentials; the security-scope candidate step produced no candidate set and the gate correctly failed closed. | Configure repository secret `AWS_BEDROCK_ROLE_ARN` and its narrowly scoped GitHub OIDC trust policy for the trusted review workflows. Never paste the role ARN or credentials into PR comments. |
| Internal content scan | The scan stopped at its explicit credential precondition before downloading the trusted ruleset. | Configure `KIRO_RELEASE_GATE_ROLE_ARN` and `KIRO_RELEASE_GATE_BUCKET` with read-only access to the expected ruleset objects, or document and review an equivalent fork-owned scanner before merge. |
| Dependency License Gate | The GitHub Dependency Graph comparison endpoint returned HTTP 403 and the action reported that dependency review is not supported for this repository. | Enable Dependency Graph in repository Settings → Security → Advanced Security, then rerun the gate. This is an unavailable license-review input, not a license finding. |
| Docker Smoke Test | Both jobs previously failed immediately on the unavailable upstream private runner group. The fork branch now targets `ubuntu-latest`, so the actual wheel/image/probe steps execute on GitHub-hosted runners. | Keep this non-privileged build/test lane on hosted runners; require the amd64 host-reachability and arm64 image-build jobs to pass before merge. |
| Security review payload size | Current Stage 2 PR #17 contains 1,444 changed files and a 5,768,798-byte rendered patch; `security-scope-review.yml` rejects any prefetched diff over 1,000,000 bytes and fails closed. | Do not merge this monolithic PR or raise/remove the cap. Split the upstream history into sequential, ancestry-preserving tranches below the cap, keeping related source/tests and re-running each tranche before merge. |

These measurements do not justify weakening or skipping security gates. Merge readiness still requires the privileged review inputs/runners, successful current-head CI and the independent human review required for security-sensitive changes.
## Upstream reconciliation tranche plan — measured 2026-11-29

To respect the 1,000,000-byte Security Scope Review ceiling, the 279 commits from upstream common base `980f8df7b8baa33a37ae17f032c0a485f8faaecb` through upstream main `58f6cfba34a0f3c6b63954200af1021abde9100c` were measured as sequential, 18-commit ranges (last range has 9 commits). The table records the GitHub Compare API patch-text size for each range before fork-owned overlays:

| Tranche | Upstream commits (exclusive → inclusive) | Endpoint SHA | Files in compare | Patch text bytes |
|---:|---:|---|---:|---:|
| 01 | 0 → 18 | `90fc195bedd7573655cef349163a30641a9af772` | 91 | 307,104* |
| 02 | 18 → 36 | `aa03ccbf01a8cb38df129fe31e269fe76a10a110` | 108 | 534,751 |
| 03 | 36 → 54 | `c451f9b8e169c2c7718d167e66f7fb763c188a02` | 130 | 372,375 |
| 04 | 54 → 72 | `671bba725371f7084ff586abd6d07cf13160115b` | 128 | 442,376 |
| 05 | 72 → 90 | `a4f31de3dfc14aa0b9f7db2e9e4e09b4e3d70957` | 138 | 391,632 |
| 06 | 90 → 108 | `9dfafc0f09a65254bd4cc2137df257f7661a67e8` | 140 | 392,435* |
| 07 | 108 → 126 | `2d7c400b635b9df80a5a8989eb47be7cb41d638a` | 88 | 246,069 |
| 08 | 126 → 144 | `db2b453e5331f31267d1a72b74bb0cadfe7a5d0a` | 87 | 344,271 |
| 09 | 144 → 162 | `bad1330cc43b9ce4443c24362cf8ae01c47fae08` | 69 | 224,682 |
| 10 | 162 → 180 | `f251ec0946a09b6f22d6aa996fff8c382803f364` | 108 | 433,877 |
| 11 | 180 → 198 | `d08d71a5e79e7cfac606818764f81f0c7a195226` | 157 | 543,999 |
| 12 | 198 → 216 | `75fd2b46f5551c395ce7e0722a954d7deefe81e7` | 156 | 644,012 |
| 13 | 216 → 234 | `703b3269efea5b9a040e72565322a8c8e91c0c55` | 145 | 431,082 |
| 14 | 234 → 252 | `6f37839bfb2df98dabcd7e223fc311168a41d31c` | 84 | 333,205 |
| 15 | 252 → 270 | `cd12d3e25b6168c8fc7b1ee6b1965568ab62eb59` | 114 | 382,784 |
| 16 | 270 → 279 | `58f6cfba34a0f3c6b63954200af1021abde9100c` | 104 | 342,759 |

\* Three files in tranche 01 and four in tranche 06 had no textual patch in the Compare API response (for example binary/large generated assets); GitHub's actual PR diff and the Security Scope Review are the authoritative final size checks.

All measured text-patch ranges are below 1 MB, with the largest at 644,012 bytes, leaving margin for the already-present fork overlay. These are measured ranges, **not yet created or merged PRs**.

### Integration protocol for each tranche

1. Wait for Stage 1 PR #18 to merge with its security-sensitive CI and independent human review complete. Do not treat the current Stage 2 integration-reference PR as mergeable.
2. Starting from the then-current fork `main`, create a two-parent merge commit whose first parent is that `main` commit and whose second parent is the relevant upstream endpoint SHA in the table. Set the tree to the upstream endpoint tree, then re-apply only the reviewed MoonWitness/fork-owned overlays (including the approved Stage 1 runtime/security files where they differ).
3. Open one tranche PR to `main`, verify its actual generated patch remains below 1,000,000 bytes, and require its own CI/security-scope/denial-differential/review gates to pass. Merge with a merge commit so upstream ancestry is retained.
4. Repeat from the newly merged `main` for the next endpoint. Do not squash/rebase away the upstream merge ancestry, and do not carry the same MoonWitness overlay as a new diff in every later tranche.
5. After tranche 16, close the old monolithic Stage 2 integration-reference PR as superseded, after verifying `main` contains the complete upstream endpoint and fork overlays.

This sequence keeps each security-review unit small while preserving the exact upstream commit ancestry and allowing source/test changes to travel together inside the same upstream range.
## Required release safety gate

Production publishing must be impossible by default on the fork until all project-owned values are configured. Add one explicit repository variable (proposed name \`FORK_RELEASES_ENABLED\`, default absent/false) and gate every publishing caller on both:
- exact repository identity/allowed owner; and
- explicit release opt-in.

The guard must cover nightly Docker/CLI publishing, tag releases, installers, package registries and updater feeds. It must not gate ordinary PR CI, CodeQL or dependency review.

Do not put the guard only inside a reusable publisher if a caller can bypass it; guard the top-level event/caller as well as the publisher job. Reusable workflows should also fail closed when destination configuration is absent.

## Issue automation

GitHub Issues is disabled for \`mileyaffarizi-source/KiroCrew\` (the create-issue API returned HTTP 410). This prevents issue-creating and issue-labeling automations from completing. Until Issues is enabled:
- track work in \`tasks.json\` and pull requests;
- don't pretend an issue was created;
- disable only issue-dependent jobs or make them exit with a clear “Issues disabled” notice;
- keep non-issue CI gates operational.

## Node 26 evaluation

\`.nvmrc\` currently pins Node 24; website package metadata requires Node \`>=22.12.0\`; desktop packaging uses Electron Builder and native dependencies. Do not change Node to 26 without:
- checking Electron's supported embedded Node/runtime matrix;
- testing all website, Electron and CLI dependency installs;
- building Windows, macOS and Linux desktop artifacts;
- running native module, Playwright and unit test suites;
- updating the lockfile and CI setup consistently.

A version bump is a separate evidence-backed change, not a string replacement.

## Required implementation sequence

1. Generate a full workflow inventory (trigger, permissions, secrets, runner, reusable calls, external destinations, branch protections).
2. Classify each workflow as fork-safe, needs configuration, upstream-only or release-disabled.
3. Verify repository Actions settings, default-branch approval rules, environments, variables, secrets and rulesets.
4. Add a minimal release opt-in and fail-closed destination checks only where missing.
5. Confirm all ordinary CI/security checks remain active for pull requests.
6. Run a dry-run/build-only release that cannot upload or move any channel alias.
7. Enable publishing only after the owned updater feed, signing credentials and registry namespace are verified.

## Acceptance criteria

- No duplicate scanners or overlapping automation added.
- All normal PR CI and security checks run on the fork with hosted runners.
- No fork workflow can publish to an upstream Kiro/Amazon feed, bucket, registry or release endpoint.
- Publishing is disabled by default until explicitly opted in and fully configured.
- Privileged \`workflow_run\` jobs use trusted workflow definitions and never execute untrusted fork code.
- Issue-dependent jobs have an honest behavior while Issues are disabled.
- Node 26 is not adopted until the full build/test matrix is green.
