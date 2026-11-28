# Arsy Control Plane and Host Agent Contract

## Purpose

Define how the desktop/web workspace can control a local or remote machine through the Arsy Go Control Plane and a Go Host Agent. This contract deliberately separates two protocols:

- **ACP** is the local agent-runtime protocol between the workspace gateway/host supervisor and a coding or task agent.
- **Arsy Host Control Protocol** is the device/job protocol between the workspace client, control plane and host agent.

ACP must not be stretched into a device-management protocol. A remote desktop action must not launch arbitrary unauthenticated shell commands.

## Components and ownership

| Component | Runtime | Owns | Must not own |
|---|---|---|---|
| Desktop/Web/CLI | Electron today; browser/CLI surfaces | User experience, host picker, task view, approval UI | Fleet credentials or remote privilege escalation |
| Workspace Gateway | Existing Python service initially | Sessions, memories, schedules, skills, tool policy, ACP lifecycle | Global device identity across all Arsy installations |
| Arsy Control Plane | Go | Device registry, pairing, access policy, routing, durable jobs, approvals, audit and fleet health | LLM inference or ACP framing |
| Arsy Host Agent | Go, installed on each target machine | Device identity, outbound connection, job lifecycle, local execution supervision, host capabilities and result reporting | User-facing workspace or model selection |
| ACP Runtime | One selectable harness per task/session | Agent inference, tool requests, ACP messages and runtime session | Remote host enrollment or fleet authorization |

## Topology

\`\`\`mermaid
flowchart TD
  UI[Desktop / Web / CLI]
  CP[Arsy Go Control Plane]
  HA[Go Host Agent on target host]
  GW[Workspace Gateway / Local Supervisor]
  ACP[Selected ACP Runtime]
  TOOLS[Host tools under policy]
  UI -->|HTTPS API + event stream| CP
  HA -->|Outbound authenticated channel| CP
  CP -->|Leased job dispatch| HA
  HA -->|Local authenticated IPC| GW
  GW -->|ACP stdio JSON-RPC| ACP
  ACP -->|Tool request| GW
  GW -->|Policy + approval gate| TOOLS
  TOOLS --> GW
  GW --> HA
  HA --> CP
  CP --> UI
\`\`\`

The desktop does not need a direct inbound listener on a user's machine. A host agent initiates an outbound connection to the control plane, so NAT and firewall traversal do not require opening a remote shell port.

## Connection model

Proposed v1 transport:

- HTTPS for enrollment, device metadata, job creation, approvals and history.
- A persistent outbound WebSocket or HTTP streaming connection from Host Agent to Control Plane for job delivery and status events.
- Local IPC between Host Agent and workspace gateway (Unix domain socket / named pipe, with loopback-only authenticated fallback where IPC is not practical).
- ACP stdio JSON-RPC between the local gateway/supervisor and the selected runtime.

The final transport choice must be benchmarked against reconnect, backpressure, proxies, binary packaging and observability. Do not introduce gRPC solely for fashion if the current product already relies on WebSocket and HTTP semantics. Version every message envelope.

## Enrollment and device identity

1. User authenticates to the Control Plane using the project's supported identity system.
2. User creates a one-time pairing grant scoped to one workspace and one host enrollment.
3. The Host Agent generates a unique device key pair locally. Private key material never leaves the host.
4. The pairing grant is exchanged for a device certificate or narrowly scoped, rotatable device credential.
5. Control Plane records a stable device ID, public key fingerprint, host metadata, agent version and granted capabilities.
6. The one-time grant is consumed and cannot be replayed.
7. Revocation immediately rejects new connections and jobs; an offline host is marked revoked and must re-enroll.

The preferred production mechanism is asymmetric device identity (for example, mTLS certificate or signed challenge-response). Short-lived access tokens may be minted after device proof for API calls. Do not embed a shared fleet-wide secret in desktop installers or host-agent binaries.

## Host capability declaration

The host reports a versioned, declarative capability document, not arbitrary environment dumps. Examples:
- OS and architecture;
- host-agent version and supported protocol versions;
- available workspace roots by opaque IDs;
- available runtime adapters and their install/health status;
- sandbox modes and policy enforcement capabilities;
- resource summary within privacy limits;
- supported transfer mechanisms.

Never report raw secrets, environment variable values, full home paths, shell history or full installed-software inventories by default.

Capabilities are hints for scheduling, not authorization. Every job is re-authorized by the host and control plane at execution time.

## Job envelope

Minimum versioned job request:

\`\`\`json
{
  "protocol_version": "1",
  "job_id": "durable-server-generated-id",
  "idempotency_key": "client-generated-unique-key",
  "workspace_id": "workspace-id",
  "target_device_id": "device-id",
  "session_id": "workspace-session-id",
  "runtime": {
    "kind": "acp",
    "backend_id": "opencode"
  },
  "task": {
    "text": "user-approved task",
    "working_directory_ref": "registered-workspace-ref"
  },
  "policy": {
    "approval_mode": "ask",
    "capability_profile": "least-privilege-profile"
  },
  "deadline": "RFC3339 timestamp"
}
\`\`\`

This shape is illustrative. Production schemas must be generated/validated from a versioned contract. Do not accept arbitrary filesystem paths, command strings, credentials or unrestricted environment maps from the desktop. Resolve workspace references to host-authorized roots.

## Job lifecycle

Use an explicit state machine:

- \`queued\`: accepted by the Control Plane, not yet leased.
- \`leased\`: assigned to a live host for a bounded lease period.
- \`accepted\`: host verified target, policy and runtime capability.
- \`awaiting_approval\`: a protected action requires user approval.
- \`running\`: execution started on the target host.
- \`streaming\`: progress/output events are being emitted.
- \`cancelling\`: cancellation requested and being acknowledged.
- \`succeeded\`, \`failed\`, \`cancelled\`, \`expired\`, \`rejected\`: terminal outcomes.

The Host Agent renews a bounded lease while active. A disconnected host must not be assumed to have stopped; the control plane should report \`unknown/reconciling\` until the host reconnects or the lease expires and reconciliation rules resolve the job. A retry must use the same idempotency key and must not silently start a second write-producing job.

## Approval and policy boundary

- All host actions are denied by default unless the host policy grants them.
- ACP tool requests pass through the existing workspace PreToolUse gate and policy ceiling.
- Host-level policy is an independent ceiling; the runtime cannot weaken it.
- Sensitive actions (filesystem outside approved roots, destructive commands, credential access, service management, network changes, package installation) require explicit approval or a policy grant.
- Approval is bound to job ID, host ID, action digest, scope, expiry and requesting user.
- A materially changed action invalidates the prior approval.
- The host verifies approval itself; a UI-only disabled button is not a security boundary.
- Every decision and action is audited with correlation IDs and result status.

## Events and audit

Every event carries:
- protocol version;
- event ID;
- job ID;
- device ID;
- monotonic sequence number per job;
- timestamp;
- event type;
- bounded payload;
- trace/correlation ID.

Events are append-only from the perspective of the audit store. Duplicate delivery is expected and consumers must de-duplicate by event ID/sequence. Output is size-bounded and secrets are redacted before persistence and forwarding.

## Failure and recovery

- Heartbeat timeout moves the device to disconnected; it does not imply job completion.
- Reconnect authenticates the device and sends last acknowledged sequence per job.
- Host replays missing events within retention; otherwise sends a reconciliation snapshot.
- Job lease expiry does not automatically re-execute a write task.
- Cancellation is best effort but must be reported accurately.
- Device revocation cancels or fences active jobs according to an explicit policy.
- Protocol version mismatch fails with a diagnosable compatibility response.
- Host upgrades use signed artifacts and staged rollout; downgrade policy is explicit.

## Local standalone mode

The workspace must continue to work without a Control Plane:
- local gateway and ACP runtime run on the same machine;
- local IPC is authenticated;
- no external device enrollment is required;
- users can choose a remote-only workspace deliberately if that feature is enabled;
- adding a Control Plane must not be required for basic local chat/coding.

## Threat model checklist

- Pairing grant theft/replay.
- Device private-key theft and revocation.
- Stolen desktop session attempting cross-workspace dispatch.
- Replay or duplicate job delivery.
- Host agent impersonation.
- Job target substitution.
- Path traversal and symlink escape.
- Approval replay or action-digest mismatch.
- Output exfiltration through logs/artifacts.
- Runtime binary replacement and update rollback.
- Control-plane outage and stale leases.
- Malicious or compromised ACP runtime.

## Acceptance criteria

- A sequence diagram covers desktop → Control Plane → Host Agent → workspace gateway → ACP runtime.
- A host cannot join without a one-time scoped pairing grant and device proof.
- Jobs are target-bound, idempotent, leased and auditable.
- Local policy and existing ACP tool gates remain effective.
- No public inbound shell port is required.
- Host reconnect and duplicate event delivery are tested.
- Local standalone mode remains fully supported.
