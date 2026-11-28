# Universalization Baseline Audit

**Audit date:** 2026-11-28  
**Repository:** `mileyaffarizi-source/KiroCrew`  
**Audited baseline:** `main` at `980f8df7b8baa33a37ae17f032c0a485f8faaecb`  
**Purpose:** Prepare an independently branded, provider-neutral agent workspace that can later integrate with the Arsy Go Control Plane.

## Executive finding

This repository is not a small Kiro-only desktop wrapper. It already contains a substantial agent workspace, a React/Vite web UI, an Electron desktop shell, an ACP transport and a broad set of selectable ACP harness adapters. Its architecture and security tests should be preserved.

The main universalization issue is not the absence of alternate runtimes. It is that **KAS is selected implicitly when the user has not explicitly chosen a backend**, and several storage, desktop, package, update and documentation identities are still tied to Kiro/Amazon infrastructure.

The correct strategy is therefore:

1. Preserve the existing ACP/harness abstraction and its security invariants.
2. Make first-run runtime selection neutral and explicit.
3. introduce a product-owned data/config namespace with safe migration.
4. decouple desktop/package/updater identity.
5. integrate Arsy host control as a separate protocol/layer from ACP.
6. rebrand only after the identity and migration contracts are agreed.

## Verified repository baseline

| Area | Current implementation |
|---|---|
| Backend | Python package `kiro_crew`, asyncio/aiohttp gateway |
| Web UI | React + TypeScript + Vite under `website/` |
| Desktop | Electron under `website/electron/` |
| ACP | JSON-RPC 2.0 over stdio; shared provider/runtime abstractions |
| LLM/provider seam | `LLMProvider` / `AcpProvider`; `agent.provider` is fixed to `acp` |
| Harness selection | `agent.acp_backend` and registry in `src/kiro_crew/agent_sdk/backends.py` |
| Python package | `kirocrew`, version `0.15.0`, Python `>=3.12` |
| Node | `.nvmrc` is `24`; website package engine is `>=22.12.0` |
| Desktop packaging | Electron Builder; Electron package version `~44.9.1` |
| CI/security | Existing extensive build, desktop, CodeQL, dependency review/vulnerability, test and release workflows |
| License signal | README badge and Python metadata identify Apache-2.0; retain and review LICENSE/NOTICE/THIRD-PARTY-NOTICES before redistribution |

### Existing ACP backend coverage

The baseline registry and harness-parity specification identify 12 selectable backends:

- Kiro CLI
- KAS
- Claude Code
- Strands
- Codex
- OpenCode
- Pi
- Goose
- DeepSeek Harness
- GitHub Copilot CLI
- MiMo Code
- Google Antigravity

The exact installed/available state is machine-dependent and must continue to be represented separately from whether a backend is supported or permitted by policy. Do not flatten capability, governance permission, installation readiness and runtime health into one boolean.

### Kiro-specific coupling confirmed

| Surface | Current coupling | Required disposition |
|---|---|---|
| Default runtime | `DEFAULT_ACP_BACKEND = ACP_BACKEND_KAS` | Replace implicit KAS default with neutral first-run selection/discovery |
| Backend adapters | KAS and Kiro CLI are selectable | Retain as optional compatibility adapters |
| Data home | Backend default `~/.kiro/crew` | Move to product-owned platform paths with migration |
| Environment override | `KIROCREW_HOME` | Introduce neutral override; retain this as deprecated alias |
| Legacy storage | `~/.kirocrew` plus recovery breadcrumb | Preserve import/recovery path |
| Agent config | `~/.kiro/agents` and project `.kiro` conventions occur in the architecture | Define neutral manifest/storage; keep Kiro import/export adapter |
| Desktop identity | `com.amazon.kiro.crew`, KiroCrew product/package names | Replace Amazon/Kiro bundle identity before shipping independent installers |
| Desktop protocol | `kirocrew://` | Version and migrate protocol handling; don't break existing deep links |
| Update infrastructure | `crew.kiro.dev` feeds | Do not ship an independent build pointed at upstream update infrastructure |
| Repository metadata | Some package metadata/links point to `kirodotdev/KiroCrew` | Point to this maintained fork only after release ownership is ready |
| CLI/Python package | `kirocrew`, `kiro_crew` | Defer rename until a compatibility/import/entrypoint migration is designed |

## Important architectural boundary

**ACP is the agent-runtime protocol. It is not the remote-host control protocol.**

Keep the existing ACP provider seam and harness adapters responsible for agent runtime sessions. Arsy should separately own device identity, secure pairing, host registry, job routing, approvals, cancellation, health and audit. A host agent on the target machine should start the selected ACP runtime locally. Never expose arbitrary remote shell execution as a substitute for a host-agent contract.

The current provider design intentionally fixes `agent.provider` to `acp`. Do not add direct vendor-provider branches that bypass ACP permissions, tool gates, backend capability checks or harness-parity tests.

## Runtime selection target

A clean installation must not silently start KAS, Kiro CLI or another vendor-specific runtime merely because a configuration value is absent.

Preferred behavior:
- First run discovers which supported harnesses are installed.
- User explicitly chooses a default, or explicitly enables a documented product-neutral auto-selection policy.
- An unavailable choice returns an actionable install/setup path.
- KAS and Kiro CLI remain optional choices, not hidden dependencies.
- Existing users retain their explicit stored backend choice through upgrade.

No default should be changed until the exact selection semantics, migrations and tests are mapped.

## Data-home target

Use a product-identity/path provider that can resolve separate config, data, state, cache, secret and workspace locations on Windows, macOS and Linux. The eventual app slug is intentionally not chosen in this audit.

Requirements:
- A new neutral environment override plus backwards-compatible `KIROCREW_HOME` alias.
- One authoritative resolver contract shared by Python and Electron.
- Idempotent, resumable, non-destructive migration from current and legacy locations.
- No automatic deletion of old data.
- Owner-only secret/data permissions where supported.
- An explicit rollback/recovery story.
- Kiro-specific project agent files remain importable by the optional Kiro adapter.

## Desktop/distribution target

Create one product identity manifest for display name, executable name, bundle/app ID, protocol scheme, package names, repository/homepage, maintainer and update channels. Do not replace update URLs with placeholders or guessed domains. Independent updater feeds, signing, release permissions and artifact ownership must exist before a forked installer is distributed.

Visible logo/name work is deferred until the product name is approved. Preserve all required license, copyright, NOTICE and third-party notices.

## Node/runtime decision

The current checkout pins Node 24 in `.nvmrc`, while the website package allows Node `>=22.12.0`. This audit does **not** upgrade Node. Node 26 should be evaluated against Electron Builder, native dependencies, all npm lockfiles, desktop packaging, and CI images in a dedicated compatibility change. An untested version bump is not part of universalization.

## Automation baseline

The repository already contains extensive workflows, including CodeQL, dependency review/vulnerability checks, build/test gates, desktop packaging and release workflows. Do not add duplicate scanners or generic automation merely for appearance. First classify every workflow as:
- fork-safe CI,
- review-only,
- release/publish,
- upstream/vendor-specific,
- secret-dependent,
- obsolete/overlapping.

Disable or reconfigure only workflows that can publish to upstream Kiro/Amazon infrastructure or require unavailable upstream secrets. Keep ordinary security and test gates enabled.

## Not performed by this audit

- No application source code was changed.
- No test/build was run; this audit used repository source and metadata through GitHub.
- No brand name or production update domain was invented.
- No issue was created because GitHub Issues is disabled for this repository.
- No claim is made that autonomous coding agents have started.

## Source paths inspected

- `AGENTS.md`
- `README.md`
- `pyproject.toml`
- `.nvmrc`
- `src/kiro_crew/agent_sdk/backends.py`
- `src/kiro_crew/acp_backends.py`
- `src/kiro_crew/config/paths.py`
- `src/kiro_crew/config/defaults.json`
- `website/package.json`
- `website/electron/package.json`
- `website/electron/home-dir.js`
- `docs/architecture/overview.md`
- `docs/system-specs/modules/providers.md`
- `docs/system-specs/modules/harness-parity.md`
- `docs/system-specs/modules/acp-client.md`
- `docs/system-specs/modules/agent-host-contract.md`
- `.github/workflows/`
