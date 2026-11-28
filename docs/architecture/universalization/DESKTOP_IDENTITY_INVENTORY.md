# MoonWitness — Desktop, Package and Update Identity Inventory

## Product direction

The product-facing identity is **MoonWitness — Autonomous Agent Workspace**.

**Primary tagline (preserve exact spelling and capitalization):**

> When The Moon Witness, We Share A Message

The source repository remains named KiroCrew during this migration. MoonWitness is the user-facing universe; Arsy is the Go Control Plane / Host Agent identity behind it; ACP remains the agent-runtime protocol.

See [MOONWITNESS_PRODUCT_NARRATIVE.md](../../brand/MOONWITNESS_PRODUCT_NARRATIVE.md) for voice, interface vocabulary and visual direction.

## Verified legacy identity references

| Surface | Current value observed | Required disposition |
|---|---|---|
| Desktop bundle ID | com.amazon.kiro.crew | Replace before independent production installer; choose an owned reverse-domain ID first |
| Electron product name | KiroCrew | Transition display name to MoonWitness after package/data/update migration is ready |
| Electron package | kirocrew-desktop | Coordinate package identity and side-by-side installation |
| Linux executable | kirocrew-desktop | Introduce MoonWitness executable without colliding with upstream install |
| Debian/RPM | kirocrew | Define an upgrade/conflict strategy |
| Protocol | kirocrew:// | Preserve legacy deep links while adding the approved MoonWitness scheme |
| Updater | updates.crew.kiro.dev / crew.kiro.dev | Never use upstream update feeds for independent builds |
| Repository metadata | kirodotdev/KiroCrew | Point project links to mileyaffarizi-source/KiroCrew when release ownership is ready |
| Python distribution/import | kirocrew / kiro_crew | Preserve compatibility shims and a deprecation window |
| CLI | kirocrew | Add a MoonWitness command only after package ownership is verified |
| Web package | kirocrew-website | Align with the approved identity manifest |
| Electron metadata | Kiro Crew display name, maintainer and descriptions | Update to MoonWitness and project-owned support metadata |
| Release workflows | Upstream runner groups, signing and feed assumptions | Separate fork-safe CI from production publishing |

This inventory is based on package metadata, README, home resolver and workflow files. It is not a complete repository-wide identity scan. Release gate must scan source, generated assets and built installers.

## MoonWitness interface vocabulary

| Term | User-facing meaning | Operational companion |
|---|---|---|
| The Threshold | First-run / entry | Welcome and setup |
| Mission Board | Work orchestration | Tasks, runs, queues |
| StoryTelling | Mission/session lifecycle | Timeline and artifacts; no private chain-of-thought |
| Exposure / Fact Exposure | Inspectable evidence | Sources, logs, diffs and test results |
| Change Advisory Board | Human governance | Approvals and policy review |
| Breath Electric | Live system pulse | Runtime health, host heartbeat and presence |
| Chasing Heart | Mission pursuit/progress | Agent activity |

Pair poetic labels with plain technical descriptions. Keep errors, settings, diagnostics and permission prompts literal. Do not imply Kiro/Amazon endorsement; Kiro is an optional compatible runtime only.

## Product identity manifest

Create one canonical manifest consumed by desktop packaging, metadata and release tooling. Suggested fields:

- display name: MoonWitness
- product descriptor: Autonomous Agent Workspace
- tagline: When The Moon Witness, We Share A Message
- stable slug: pending ownership check
- reverse-domain bundle ID: pending domain ownership
- executable and protocol scheme: pending compatibility design
- repository: mileyaffarizi-source/KiroCrew
- homepage and support contact: pending project-owned destinations
- stable / insider / nightly update feeds: pending project-owned infrastructure

Production release must fail closed when a required production value is missing. Do not invent an updater URL, support address or owned reverse-domain identifier.

## Compatibility plan

### Desktop app and protocol
- Preserve an explicit old kirocrew:// handler for the compatibility window.
- Register a MoonWitness protocol only after validation, deep-link tests and side-by-side install tests.
- Validate and normalize deep links before forwarding them to the gateway.
- Avoid bundle ID or auto-update channel collisions with upstream installs.

### Python package and CLI
- Do not bulk-rename kiro_crew imports.
- Add new package/command identities only after package registry availability and ownership are verified.
- Keep old command and import compatibility for a documented deprecation period.
- Preserve user configuration and migration behavior.

### Updater
- Independent builds must not point at crew.kiro.dev or another upstream endpoint.
- Project-owned feeds require TLS, signed metadata, signature verification, staged rollout, rollback and revocation response.
- Align update channels and artifact names across Electron Builder, backend version stamps, installer manifests and release workflows.
- Do not publish until project-owned feed secrets and signing credentials exist.

### Licenses and upstream notices
- Preserve LICENSE, NOTICE, copyright headers and THIRD-PARTY-NOTICES as required by the upstream license.
- Rebranding does not transfer ownership of upstream contributions or trademarks.
- Do not imply endorsement by Amazon, Kiro or upstream maintainers.
- Maintain derivative/fork attribution where required.

## Production release blockers

- MoonWitness product narrative and exact tagline are used consistently.
- Stable slug and owned reverse-domain ID are verified.
- Repository, homepage and support metadata are project-owned.
- App IDs and protocols pass side-by-side install and migration tests.
- No upstream updater URL remains in built artifacts.
- Project-owned update feed and signing key are operational.
- Release workflows do not require upstream-only credentials or runners.
- Package names are available and controlled.
- License and third-party notices remain intact.
- Full identity scan and installer smoke tests pass.

## Non-goals

- Removing upstream legal attribution.
- Choosing permanent bundle IDs or package names before ownership verification.
- Publishing independent installers before update infrastructure exists.
