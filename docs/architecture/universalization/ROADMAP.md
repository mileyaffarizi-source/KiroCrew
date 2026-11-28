# Universal Agent Workspace — Roadmap

This roadmap converts the baseline audit into independently executable workstreams. The existing ACP runtime and security architecture are assets: universalization must improve the default experience without weakening the permission boundary.

## Product target

An extensible agent workspace with:
- desktop, web and CLI surfaces;
- multiple interchangeable ACP agent runtimes;
- reusable agents, skills, tools, MCP integrations and persistent sessions;
- local-first operation;
- optional Arsy Go Control Plane integration for local and remote hosts;
- explicit policy, approval and audit for machine actions;
- independent packaging, update and release infrastructure.

The product display name is intentionally undecided. Avoid irreversible branding changes until that decision exists.

## Architecture boundaries

| Layer | Owns | Does not own |
|---|---|---|
| Desktop/Web/CLI | User experience, task/session views, setup and approval UI | Remote privilege or model-specific runtime internals |
| Workspace gateway | Sessions, memory, task lifecycle, schedules, policies and ACP client | Device identity across the Arsy fleet |
| ACP harness adapter | Runtime launch, protocol, runtime-specific capability mapping | Remote host selection and device trust |
| Arsy Control Plane (Go) | Devices, identity, pairing, routing, jobs, approvals, audit and fleet health | LLM inference or ACP protocol semantics |
| Arsy Host Agent (Go) | Authenticated local execution, job lifecycle, local policy enforcement and runtime supervision | User-facing workspace UI |
| Model access | Credentials and model choice owned by the selected harness/runtime | Hidden direct-provider bypasses around ACP |

## Phased delivery

### Phase 0 — Baseline and fork safety (foundation)

Status: **documented in this branch**

- Record current commit and architecture.
- Inventory runtime, storage, desktop, package, updater and release coupling.
- Preserve upstream notices and license obligations.
- Keep default branch untouched until the foundation PR is reviewed.

Exit gate: baseline audit and task ownership manifest exist.

### Phase 1 — Runtime neutrality (P0)

- Remove KAS as the silent default when no user choice exists.
- Implement clean first-run discovery and explicit harness selection.
- Keep all existing adapters and capability distinctions.
- Verify at least one non-Kiro runtime on a clean host without Kiro CLI/KAS credentials.
- Keep KAS/Kiro CLI available as optional backends.
- Preserve ACP tool gate, host contract and harness parity.

Exit gate: fresh install can complete setup and execute a safe task with a non-Kiro harness; no regression in Kiro adapter tests.

### Phase 2 — Product-neutral paths and agent config (P0)

- Introduce an application identity/path resolver with config/data/state/cache/secrets separation.
- Add a neutral environment override; retain `KIROCREW_HOME` as a deprecated alias.
- Migrate current `~/.kiro/crew` and legacy `~/.kirocrew` safely.
- Keep Python and Electron path resolution identical.
- Define a generic agent manifest; project-level Kiro configuration remains an optional import/export format.

Exit gate: existing data survives upgrade and rollback; fresh installs use product-owned paths.

### Phase 3 — Desktop identity and distribution (P1)

- Inventory all app IDs, package names, protocol schemes, icons, repository metadata, telemetry, updater feeds, signing and release endpoints.
- Define one product identity manifest.
- Replace Amazon/Kiro identifiers and upstream update destinations only after independent endpoints and signing are operational.
- Preserve protocol/data compatibility and attribution notices.
- Apply approved display name, logo, website and installer identity.

Exit gate: installers, auto-update, deep links and release workflows use project-owned infrastructure end-to-end.

### Phase 4 — Arsy Control Plane integration (P1)

- Separate host-control protocol from ACP.
- Define device enrollment/pairing, credentials, revocation and host capability reporting.
- Define durable job IDs, idempotency, dispatch, streaming status, cancellation and reconnect.
- Define approval/policy handoff and immutable audit events.
- Add Go Host Agent integration while retaining standalone local mode.

Exit gate: one desktop task can be dispatched to a chosen local or remote host, executed there, and returned with an auditable result.

### Phase 5 — Compatibility, CI and release hardening (P1)

- Run ACP backend smoke tests by backend and platform.
- Distinguish supported, installed, permitted, tested and unmeasured.
- Test secrets isolation, tool permissions, MCP, session resume, cancellation and runtime failures.
- Audit fork workflows for upstream-only secrets and release URLs.
- Evaluate Node 26 separately; do not bump until Electron/native dependency CI passes.
- Reuse existing CodeQL, dependency review, vulnerability and test workflows.

Exit gate: non-Kiro clean-machine path and desktop distributions are reproducible; fork workflows cannot publish upstream artifacts.

## Parallel execution model

Five workstreams are defined in `tasks.json`. They may proceed in parallel on isolated branches, with explicit path ownership:

1. Runtime selection and ACP neutrality.
2. Data-home/config namespace.
3. Desktop/distribution identity.
4. Arsy Control Plane contract.
5. QA, compatibility and fork-safe automation.

Integration order:
- The baseline is shared by all streams.
- Runtime, data-home, desktop identity and QA inventory can begin in parallel.
- Control Plane work begins with a contract and can proceed in parallel, but implementation must wait for the host/runtime boundary review.
- Final integration and branding wait for path and identity contracts.
- Every stream submits a reviewable PR; no agent pushes directly to `main`.

## Non-negotiable engineering rules

- Do not make KAS or Kiro CLI a hidden requirement.
- Do not replace one implicit vendor default with another.
- Keep ACP as the single agent-runtime seam unless a separately reviewed architecture decision proves otherwise.
- Do not bypass tool approval, permission gates, policy ceilings or host trust.
- No unauthenticated remote execution.
- Do not delete old data during migration.
- Do not invent an updater endpoint or release credential.
- Do not remove/overwrite upstream license, copyright, NOTICE or third-party attribution.
- Do not bump Node or Electron without running the matching CI/package matrix.
- Do not duplicate existing GitHub security workflows.
- Mark capabilities as unverified when evidence is absent.

## Definition of done

The fork is independent when a new user can install it, select a non-Kiro ACP runtime, configure their own model/runtime credentials, keep data in an application-owned directory, use local-only mode without a control plane, optionally pair a remote host through Arsy, receive signed updates from project-owned infrastructure, and build/release without Kiro/Amazon credentials or services.
