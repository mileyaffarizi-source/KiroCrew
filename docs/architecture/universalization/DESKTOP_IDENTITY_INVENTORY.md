# Desktop, Package and Update Identity Inventory

## Purpose

This is a verified inventory for preparing an independently maintained distribution. It does not select the final product name. The repository is still named \`KiroCrew\`; the target product identity must be approved before changing permanent bundle IDs, package names, protocols or update endpoints.

## Verified identity references

| Surface | Current value observed | Risk / required action |
|---|---|---|
| Desktop bundle identifier | \`com.amazon.kiro.crew\` | Must not ship in an independent installer; replace only after choosing a permanent reverse-domain ID |
| Electron product name | \`KiroCrew\` | Replace at the coordinated rebrand stage |
| Electron package name | \`kirocrew-desktop\` | Coordinate with installer and updater migration |
| Linux executable | \`kirocrew-desktop\` | New name must not collide with the upstream install |
| Debian/RPM package | \`kirocrew\` | New package identity requires an explicit upgrade/conflict strategy |
| Desktop protocol | \`kirocrew://\` | Preserve old deep links during a transition; add new scheme only after testing |
| Updater feeds | \`updates.crew.kiro.dev\` / \`crew.kiro.dev\` | Independent builds must never consume or publish to upstream feeds |
| Repository metadata | \`kirodotdev/KiroCrew\` in package metadata and links | Change only to the maintained project repository |
| Python distribution | \`kirocrew\` | Package rename requires compatibility/deprecation and PyPI ownership plan |
| Python import | \`kiro_crew\` | Preserve an import shim or long deprecation period |
| CLI executable | \`kirocrew\` | Keep compatibility shim while adding the new command name |
| Web package | \`kirocrew-website\` | Align with the identity manifest |
| Electron app metadata | \`CFBundleDisplayName: Kiro Crew\`, maintainer and descriptions | Replace display text and owner contact during rebrand |
| Release workflows | Existing workflows contain Kiro-specific feeds, signing and organization runner guards | Reconfigure for project-owned infrastructure before releases |
| Assets/docs | KiroCrew banners, icons, screenshots, links and translation keys | Inventory references before a coordinated replacement |

Values are from the current Electron package metadata, Python project metadata, README, desktop home resolver and workflow files. This table is not an exhaustive grep result; the final release gate must scan the whole repository, generated assets and installer outputs.

## Identity manifest

Introduce one canonical product identity manifest, consumed by packaging and metadata generation where possible. Suggested fields:

\`\`\`yaml
product:
  display_name: APPROVED_PRODUCT_NAME
  short_name: APPROVED_SHORT_NAME
  slug: APPROVED_STABLE_SLUG
  reverse_domain: APPROVED_OWNED_DOMAIN
  repository: mileyaffarizi-source/KiroCrew
  homepage: APPROVED_PROJECT_HOMEPAGE
  support_contact: APPROVED_SUPPORT_ADDRESS
desktop:
  app_id: APPROVED_REVERSE_DOMAIN_ID
  executable: APPROVED_EXECUTABLE
  protocol_scheme: APPROVED_SCHEME
updates:
  stable_feed: PROJECT_OWNED_STABLE_FEED
  insider_feed: PROJECT_OWNED_INSIDER_FEED
  nightly_feed: PROJECT_OWNED_NIGHTLY_FEED
\`\`\`

The uppercase values are required inputs, not literal values to ship. A release build must fail closed when a required production value is missing. A development build may use a documented local-only identity, but it must disable updater publishing and release signing.

## Compatibility plan

### Protocol and app identity
- Preserve an explicit old \`kirocrew://\` handler during the compatibility window.
- New installers should register the approved product scheme.
- A deep link must be validated and normalized before being forwarded to the gateway.
- Existing installed app and new app must not compete for one bundle ID or auto-update channel.

### Python package and CLI
- Do not rename \`kiro_crew\` imports in one bulk operation.
- Add a new distribution/command with a compatibility layer if a new product name is approved.
- Preserve config migration and old command behavior through an announced deprecation window.
- Verify PyPI/npm name availability and ownership before reserving names; do not assume a package name is free.

### Updater
- An independent build must not point at \`crew.kiro.dev\` or any other upstream endpoint.
- Do not replace the old URL with an invented placeholder and then build a release.
- Project-owned feeds require TLS, signed update metadata, signature verification, staged rollout, rollback and a tested incident/revocation plan.
- Update channel names and artifact names must be consistent across Electron Builder, backend version stamps, installer manifests and release workflows.
- No update publisher may run until project-owned feed secrets and signing credentials are configured.

### Licenses and upstream notices
- Preserve LICENSE, NOTICE, copyright headers and THIRD-PARTY-NOTICES as required by the upstream license.
- Rebranding does not transfer ownership of upstream contributions or trademarks.
- Do not imply endorsement by Amazon, Kiro, or the upstream maintainers.
- Maintain a clear fork/derivative attribution where required.

## Release blocker checklist

An independent production installer is blocked until all are true:
- Product name, slug and owned reverse-domain ID approved.
- Repository/homepage/support metadata points to the maintained project.
- App IDs and protocol handlers are tested for side-by-side installation and migration.
- No upstream updater URL remains in built artifacts.
- Project-owned update feed and signing key are operational.
- Release workflows have no dependency on upstream-only credentials or runners.
- Python package, npm packages and executable names are available and controlled.
- License and third-party notices are preserved.
- A full identity scan and installer smoke tests pass.

## Non-goals

- Choosing the final brand in this workstream.
- Removing upstream copyright/license notices.
- Publishing independent installers before update infrastructure exists.
