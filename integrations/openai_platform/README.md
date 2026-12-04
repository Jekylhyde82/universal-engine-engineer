# OpenAI Platform Integration — Universal Engine / Engineer

Status: governed integration foundation. Provider adapter only; no production credentials or runtime activation are included.

## Capability map
- Responses API: model invocation adapter.
- Function calling: proposal boundary; host policy must authorize every dispatch.
- Agents SDK / Agents API: optional orchestration providers; evaluate separately.
- Remote MCP: permissioned interoperability; allowlist servers and tools.
- Web search / File search: research and retrieval adapters; review provenance, privacy, and retention.
- Code Interpreter / Computer use: separately sandboxed capabilities; disabled by default.
- Realtime API / Image generation: voice and creative adapters.
- Embeddings / Batch: indexing and asynchronous workload adapters.
- Moderation / Evals: safety and evaluation adapters.

## Intrinsic asset-placement rule
Every discovered, extracted, imported, or generated capability must enter the Universal Asset Intake and Placement Pipeline. The pipeline automatically identifies candidate locations across the 9 Major Divisions, 90-system register, 184 Architecture Register, 18 Responsibility Layers, 9 UMICs, 81 Engines, and 90 core nodes.

It must:
1. Preserve source identity, provenance, licence, version, dependencies, runtime, data flows, permissions, and evidence.
2. Normalize the asset into a provider-neutral capability description.
3. Match it against the architecture registry using function, inputs/outputs, dependencies, trust boundary, lifecycle stage, and operational constraints.
4. Score fit, complementarity, duplication, conflict, security, maintainability, and integration cost.
5. Return ranked placement candidates, including multiple valid placements where an asset spans domains.
6. Identify missing registry entries as proposed architecture candidates with permanent IDs; never silently invent an approved node.
7. Automatically route the asset to the correct evaluation queue and responsible governance layer.
8. Keep discovery, extraction, recommendation, approval, integration, and deployment as distinct states.

Automatic means automatic discovery, classification, mapping, scoring, routing, and recommendation. It does not mean automatic approval, credential access, code execution, or production integration. Those require the applicable authorization and validation gates.

## Placement decision states
`DISCOVERED → EXTRACTED → NORMALIZED → MAPPED → SCORED → UNDER_EVALUATION → APPROVED → INTEGRATED`
Alternative terminal/holding states: `REJECTED`, `DUPLICATE`, `CONFLICTED`, `QUARANTINED`, `DEFERRED`, `RETIRED`.

## Provider independence and security
OpenAI is an adapter, not a parent architecture. Core interfaces remain provider-neutral. Store API keys in a secret manager or protected environment; never commit keys. Apply least privilege, spend limits, audit logging, tool allowlists, and human approval for consequential actions.

## Activation gates
Runtime discovery, dependency installation, credentials, CI, tests, security review, privacy/retention review, workload benchmarks, and nine validation gates remain required before production use.
