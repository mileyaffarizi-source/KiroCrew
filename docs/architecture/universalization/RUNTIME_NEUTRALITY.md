# Runtime Neutrality and First-Run Selection

## Verified current behavior

The codebase already has a useful and deliberately narrow agent-runtime boundary:

- \`agent.provider\` remains fixed to \`acp\`.
- \`agent.acp_backend\` selects the ACP harness.
- \`src/kiro_crew/agent_sdk/backends.py\` owns the known/selectable backend registry.
- ACP JSON-RPC runs over stdio and the provider layer owns the session lifecycle.
- Harnesses are distinguished by capability, deployment policy, install readiness and runtime health.

The public baseline currently lists 12 selectable adapters: Kiro CLI, KAS, Claude Code, Strands, Codex, OpenCode, Pi, Goose, DeepSeek Harness, GitHub Copilot CLI, MiMo Code and Antigravity.

The current default remains KAS: \`DEFAULT_ACP_BACKEND = ACP_BACKEND_KAS\`. When an unrecognized or unselectable value is loaded, the resolver degrades to \`governance_floor_backend()\`, currently the Kiro CLI floor. This behavior is not safe to change by editing one constant: a missing user choice is not the same thing as a selected-but-unavailable backend.

## Change made in this workstream

The first-run harness chooser now:
- presents **Bring your harness** before the Kiro account sign-in path;
- leaves Kiro/KAS and Kiro CLI available as explicit compatibility choices;
- places independently installable harnesses before the Kiro CLI row;
- no longer preselects Kiro CLI when the harness list opens;
- has a regression test that asserts no runtime radio is selected by default.

This is a UX step. The backend still retains its legacy KAS fallback for config loading, but the normal dashboard execution paths are now guarded by the durable first-run marker.

## Implemented server-side execution gate

The first-run marker is already owned by `KiroPrerequisiteService.initial_setup_complete`. Reuse it rather than creating a parallel state store.

Current implementation in the runtime-neutrality workstream:
- `dashboard/runtime_setup_gate.py` reads the service's public marker.
- `POST /api/chat` is refused with HTTP 428 and code `runtime_setup_required` while the marker is explicitly false.
- `POST /api/session-control/create` receives the same refusal before creating an internal session.
- The refusal happens before a chat slot or first message is created.
- When the marker is true, the existing execution path is unchanged.
- If the service or marker is unavailable/unknown, the helper does not infer that setup is incomplete; it leaves the existing route behavior unchanged. Production startup must continue registering the prerequisite service.

The same guard is now applied to the OpenAI-compatible `POST /v1/chat/completions` endpoint. That endpoint keeps its OpenAI error shape (`error.message`, `error.type`, `error.code`) while returning HTTP 428 and the same machine-readable `runtime_setup_required` code.

The response points the user to The Threshold or Settings → Agent Harness. This prevents “Set up later” from silently running a new install through the legacy KAS default on these dashboard execution paths.

The KAS default constant and governance floor are intentionally not changed yet. The config loader still needs a non-runtime “unselected” representation for all non-dashboard consumers (CLI, scheduled jobs, apps and plugin dispatch) before the legacy fallback can be removed safely. The current gate is an execution fence, not a claim that every CLI/background dispatch path has been made provider-neutral.

## Required target semantics

A new installation must have three distinct states. They must never be conflated:

| State | Meaning | Expected behavior |
|---|---|---|
| Supported | This build contains an adapter for the runtime | Can be offered by the registry |
| Installed and permitted | The runtime exists on the host and policy allows it | Can be selected and started |
| Explicitly selected | The user or administrator chose it | It becomes the effective default |
| Setup required | No runtime was selected | Show onboarding; do not silently start KAS/Kiro |

A provider being supported must not imply it is installed. An installed binary must not imply policy permission. An empty selection must not be converted into a Kiro-specific runtime.

## Backend design decision

**Do not simply change \`DEFAULT_ACP_BACKEND\` to OpenCode, Goose, Claude or another single runtime.** That replaces one vendor default with another and can fail on a clean machine where that binary is absent.

The backend should gain a distinct “selection required” state before the default resolver is changed. Candidate implementation sequence:

1. Preserve existing stored values and the current behavior for established installations.
2. Add an explicit first-run runtime-selection marker for new installations. The marker must be persisted atomically and must distinguish an old config that predates the marker from a fresh config that has no selection.
3. Represent an unselected runtime as a setup state, not as a harness id. Do not add \`auto\`, \`none\` or \`unconfigured\` to the runtime registry and then pass it to the ACP provider.
4. Gate local session creation while setup is required. Return a typed response such as \`runtime_setup_required\` with the available selectable/installed/permitted options. Do not create an ACP process on this response path.
5. Allow a deliberate local-only/remote-only mode only through an explicit setting, not as a side effect of “Set up later”.
6. When the user selects a harness, validate capability, policy and install readiness, persist the chosen stored value and clear the setup marker in one recoverable operation.
7. On upgrade, retain explicit Kiro/KAS values. Never migrate an existing user to another harness without their consent.

The exact owner for the marker and gate must be identified by the implementation agent before coding. The ACP backend registry is a leaf module and must remain free of config/platform imports; do not introduce a circular import through \`KiroCrewConfig.load()\`.

## Security and compatibility invariants

- Keep ACP as the only agent-runtime provider seam.
- Do not add a direct LLM-provider path around the ACP tool gate.
- Keep \`governance_floor_backend()\` semantics separate from a user's runtime preference. A governance floor is a recovery/security invariant, not a product default.
- Preserve the positive capability declarations for each backend.
- Do not widen any backend's permission-routing or sandbox delegation to make first-run tests green.
- Installation probes must remain truthful and actionable.
- Existing users with explicit Kiro/KAS selections continue to work.
- A non-Kiro first-run path must work without Kiro CLI, KAS credentials or a Kiro account.

## Acceptance tests still required

- Fresh config with no selection enters setup-required state and starts no KAS/Kiro process.
- Fresh config can install/select OpenCode or Goose and complete a real ACP handshake without Kiro credentials.
- Kiro/KAS remain selectable when explicitly chosen and permitted.
- Existing config with \`agent.acp_backend = "kas"\` or \`"kiro"\` retains the same selection after upgrade.
- Unavailable, denied, unknown and malformed selections return different actionable states; none silently becomes Kiro.
- Tool permission, sandbox, governance, session-resume and backend parity suites pass.
- “Set up later” cannot accidentally turn a fresh install into an implicit Kiro session.

## Non-goals

- Removing Kiro/KAS adapters.
- Renaming the Python package or application in this workstream.
- Replacing ACP with MCP or using ACP as the remote-host protocol.
- Picking one new default runtime.
