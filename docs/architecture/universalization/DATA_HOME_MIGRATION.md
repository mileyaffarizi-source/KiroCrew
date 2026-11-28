# Product-Neutral Data Home and Migration Contract

## Current state

The Python backend defaults to \`~/.kiro/crew\` and accepts \`KIROCREW_HOME\`. The resolver also knows the older \`~/.kirocrew\` location and writes a recovery breadcrumb. Electron duplicates the effective-home logic in \`website/electron/home-dir.js\`.

The existing data home is not just a config directory. It contains configuration, credentials/secrets, state, logs, sessions, memory, scheduled work and other persistent user data. It must be treated as durable user data, not disposable application cache.

## Goals

1. New installations use an application-owned, non-Kiro path.
2. Existing installations keep all data and can roll back.
3. Python and Electron always resolve the same effective home.
4. Overrides remain deterministic and testable.
5. Kiro's own global agent directory and project-local \`.kiro\` folders are not accidentally migrated or deleted.
6. Data and secrets remain owner-only wherever the platform supports it.

## Proposed path layout

The final application slug is intentionally not frozen in this document. Use a single identity manifest to supply the slug; do not hard-code it in multiple modules.

| Platform | Config | Data | State | Cache |
|---|---|---|---|---|
| Linux | \`$XDG_CONFIG_HOME/<slug>\` or \`~/.config/<slug>\` | \`$XDG_DATA_HOME/<slug>\` or \`~/.local/share/<slug>\` | \`$XDG_STATE_HOME/<slug>\` or \`~/.local/state/<slug>\` | \`$XDG_CACHE_HOME/<slug>\` or \`~/.cache/<slug>\` |
| macOS | \`~/Library/Application Support/<slug>/config\` | \`~/Library/Application Support/<slug>/data\` | \`~/Library/Application Support/<slug>/state\` | \`~/Library/Caches/<slug>\` |
| Windows | \`%APPDATA%/<slug>/config\` | \`%LOCALAPPDATA%/<slug>/data\` | \`%LOCALAPPDATA%/<slug>/state\` | \`%LOCALAPPDATA%/<slug>/cache\` |

### First migration release

Do not split the existing directory tree into multiple roots during the first migration. The safest first release is one logical app-home root under the platform's data location, with the existing relative layout retained. Introduce typed config/data/state/cache subpaths incrementally after ownership of every persisted file is mapped.

This avoids a risky “move everything and change every reader” migration at the same time.

## Environment override

The product-neutral override is **`MOONWITNESS_HOME`**.

Resolution order:
1. Validate and normalize `MOONWITNESS_HOME`.
2. If absent, accept a valid legacy `KIROCREW_HOME` override.
3. If neither is set, use the current default resolution until the copy-first default-home migration is implemented.

When both environment variables are present, `MOONWITNESS_HOME` is authoritative. An invalid preferred value is rejected safely; it does not silently fall back to a second, conflicting override. Both Python and Electron use the same path normalization and unsafe-root/system-directory rejection rules.

### Current implementation status — 2026-11-28

Implemented in the data-home workstream:
- Python resolver accepts `MOONWITNESS_HOME`.
- Electron resolver accepts the same value.
- `KIROCREW_HOME` remains a backwards-compatible alias.
- `MOONWITNESS_HOME` takes precedence when both are set.
- Tests cover precedence and the legacy alias.

Not yet implemented:
- The default path still resolves to `~/.kiro/crew` (and existing `~/.kirocrew` compatibility remains). This is intentional until migration is copy-first, resumable and rollback-safe.
- No user data is copied, moved, renamed or deleted by this change.
- A clean install does not yet switch to the MoonWitness platform-native default. Do not mark the data-home workstream complete until that separate migration and its OS matrix pass.

## Migration protocol

Migration must be copy-first, idempotent and resumable:

1. Resolve the old source and the new destination without writing either.
2. Acquire a per-user migration lock. Refuse concurrent writers rather than racing the gateway and desktop.
3. Inspect source ownership, permissions, free space and destination state.
4. Write a small migration journal outside any directory that may be replaced. It contains version, source path, destination path, phase and a non-secret manifest; never credentials or file contents.
5. Copy to a sibling staging directory. Preserve modes where safe, reject symlinks that escape the source root, and never follow special device files.
6. Verify the staged tree (file count, byte count and hashes for critical config/database/secret files).
7. Flush and atomically rename staging into the final destination on the same filesystem.
8. Keep the old source intact and mark it as migrated/read-only only after the new app home is verified.
9. On the next start, reconcile the journal and finish or roll back deterministically.

A failed copy must leave the old directory authoritative. Never delete the old data automatically. Cleanup, if ever offered, is a separate user-confirmed operation with a verified backup.

## Sensitive data

- Secret files must retain owner-only permissions (POSIX 0700 directories / 0600 files as appropriate).
- Do not print secret contents, tokens, key material or raw environment values in migration logs.
- Never copy secrets to a world-readable temporary directory.
- On Windows, preserve and verify restrictive ACLs; do not assume POSIX mode bits are meaningful.
- Never perform ownership repair as root inside a writable agent directory.
- Do not make telemetry report paths or secret-bearing filenames.
- Databases must be checkpointed/closed or copied using their supported backup mechanism before migration.

## Kiro compatibility boundary

- \`~/.kiro/agents\` belongs to Kiro CLI and remains an external runtime resource. Do not move it as part of application data migration.
- A user's project-local \`.kiro/agents\` and \`.kiro/steering\` remain in the project. The Kiro adapter may read/import them.
- The new generic agent manifest should live under the product's own home and be convertible to/from the Kiro adapter's format.
- Retain \`KIROCREW_HOME\` and \`~/.kiro/crew\` reads throughout the deprecation window.

## Python/Electron parity

There must be one normative resolver contract and two implementations tested against the same fixture matrix. Required fixtures cover:
- default path on Linux, macOS and Windows;
- XDG variables (including relative/empty/invalid values);
- AppData and LocalAppData overrides;
- new and legacy environment variables;
- tilde expansion and relative paths;
- filesystem roots and protected system directories;
- symlinks and canonical path equality;
- owner-only permissions and Windows ACL behavior;
- missing source, partially copied staging tree and interrupted rename;
- simultaneous backend/desktop startup.

## Rollback

Rollback is supported while the old home remains untouched. The resolver must be able to read the migration journal and point back to the source root. A rollback must not merge two divergent writable homes automatically; it must choose one authoritative root, preserve the other as a recoverable copy, and clearly tell the user which copy is active.

## Acceptance criteria

- A clean installation creates no data beneath \`~/.kiro\`.
- An existing installation upgrades without losing sessions, memory, schedules, config or secrets.
- Python and Electron resolve the identical canonical home.
- Interrupted migration resumes or rolls back without data deletion.
- Kiro CLI's external home and project-local Kiro files remain intact.
- Tests cover Linux, macOS and Windows path semantics.
