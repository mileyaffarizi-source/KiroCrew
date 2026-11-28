# MoonWitness — Product Narrative & Interface Language

## Product identity

MoonWitness is an autonomous agent workspace for people, missions and connected machines.

**Primary tagline — preserve exactly:**

> When The Moon Witness, We Share A Message

MoonWitness is the user-facing product universe. The source repository may remain named KiroCrew during the migration. Arsy is the Go Control Plane and Host Agent identity behind MoonWitness. ACP remains the agent-runtime protocol.

## Product promise

MoonWitness brings agent work into a coherent, inspectable universe:
- people define missions and choose the machine where work should happen;
- agents execute through explicit, swappable runtimes;
- local and remote hosts remain visible and governable;
- decisions, approvals, evidence, outputs and changes stay connected to each mission;
- users can understand what happened, where it happened, what changed and what remains unverified.

Do not claim unrestricted autonomy, consciousness, guaranteed correctness or surveillance capabilities as product facts.

## Narrative system

Use a small, consistent vocabulary. It should make the product recognizable without making ordinary operations hard to understand.

| Branded term | Meaning | Plain-language companion |
|---|---|---|
| **The Threshold** | Entry point into the MoonWitness universe | Welcome / first-run setup |
| **Mission Board** | Central work orchestration surface | Tasks, runs and queues |
| **StoryTelling** | Mission/session lifecycle narrative | Timeline, events and artifacts |
| **Exposure** | Making work inspectable | Activity and evidence |
| **Fact Exposure** | Evidence-backed facts and claims | Sources, logs, diffs and test results |
| **Change Advisory Board** | Human governance over consequential changes | Approvals and policy review |
| **Breath Electric** | Live system pulse | Health, heartbeat and host presence |
| **Chasing Heart** | Agents pursuing a mission | Activity and progress |

Main navigation may use Mission Board, StoryTelling, Fact Exposure, Change Advisory Board and Breath Electric. Every surface must retain a clear subtitle, accessible label or tooltip explaining its operational meaning.

## Voice and writing style

MoonWitness sounds curious, deliberate, human and quietly cinematic. It is confident about what the system measured and cautious about what it inferred. It is warm without pretending to be human.

Good examples:
- “Your mission is ready.”
- “The host is connected.”
- “This action needs your approval.”
- “Evidence captured.”
- “The run stopped before making changes.”

Avoid vague “magic happened” language for real system behavior. Do not say “the agent knows” where there is only a heuristic or model inference. Keep error messages, approval prompts and destructive-action confirmations literal.

## Interface hierarchy

### The Threshold
The first-run experience introduces the user's workspace and available runtimes. It must not require a Kiro account, Kiro CLI, KAS or vendor-specific credentials. A user can choose a local runtime, configure one later or explicitly connect a remote host through Arsy.

### Mission Board
The operational center for creating missions, dispatching work, monitoring status and reviewing completed runs. Use precise task states: Queued, Running, Needs approval, Succeeded, Failed, Cancelled.

### StoryTelling
A chronological, evidence-backed account of a mission: user intent, planned steps, tool calls, approvals, changed files, test output, artifacts, retries and final outcome. It must not expose hidden chain-of-thought or private model reasoning.

### Fact Exposure
An inspectable evidence surface. Each fact links to a source such as a file diff, command result, runtime event, test result or external reference. Missing evidence is marked Unverified, never filled with invented status.

### Change Advisory Board
Governance for approvals and consequential changes. Approval records are bound to the actual action, target host, scope and expiration. A changed action requires a new approval.

### Breath Electric
A live health surface for gateway, control plane, hosts, runtime adapters and active sessions. Distinguish Connected, Degraded, Disconnected, Unknown and Revoked. A stale heartbeat is not a successful host state.

## Visual direction

The interface should feel like an original living universe, not a generic AI chat product:
- cinematic depth and layered spatial composition, used with restraint;
- observatory/cosmic atmosphere balanced by high-contrast operational surfaces;
- light, motion and particles tied to actual system state;
- expressive mission cards and timelines rather than identical dashboard cards;
- strong typography and clear information density;
- reduced-motion preference respected; animation never hides status or delays critical controls.

Avoid overusing stars, moons, gradients, neon borders and decorative particles. The brand is not wallpaper: its visual language reinforces orientation, evidence, agency and trust.

## Terminology map

| Technical concept | MoonWitness-facing presentation |
|---|---|
| Workspace | MoonWitness Workspace |
| Task queue | Mission Board |
| Agent session history | StoryTelling |
| Logs, traces and artifacts | Fact Exposure |
| Approval and permission dialog | Change Advisory Board |
| Host heartbeat and service health | Breath Electric |
| Agent execution progress | Chasing Heart |
| Onboarding / first-run | The Threshold |
| Go Control Plane | Arsy Control Plane (technical detail) |
| Go Host Agent | Arsy Host Agent (technical detail) |
| ACP backend | Agent Runtime / Harness (show selected runtime name) |

## Product and technical boundary

MoonWitness is not locked to one agent vendor, model provider or runtime. Runtime selection remains explicit and capability-based. Kiro and KAS can remain optional compatibility adapters, but must not be presented as required sign-in or default paths.

Arsy controls hosts and dispatches jobs. ACP controls agent-runtime sessions on the selected host. These protocols stay separate.

## Accessibility and safety

- Branded labels have accurate accessible names.
- Critical actions name their target and consequence in plain language.
- Color and animation are never the only status indicators.
- Approval dialogs show the action, target, scope and expiration.
- StoryTelling contains operational events and evidence, not private chain-of-thought.
- The product distinguishes execution from draft, simulation or plan.

## Exact primary tagline

**When The Moon Witness, We Share A Message**
