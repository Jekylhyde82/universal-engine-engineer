# Universal Asset Intake and Automatic Placement Pipeline

## Requirement
No extracted asset is left as an orphaned download, repository, package, model, agent, API, dataset, workflow, document, credit, service, or capability. Every asset is automatically fingerprinted, classified, mapped to candidate architecture locations, scored, and routed.

## Registry search order
1. Exact capability/function match.
2. Existing engine, system, node, UMIC, division, or responsibility layer that owns the function.
3. Complementary capability and dependency relationships.
4. Cross-division placement where the asset has multiple roles.
5. New candidate proposal when no adequate existing location exists.

The system must not force a fit. “No suitable placement found” is a valid result and creates a governed candidate proposal.

## Asset record
Each asset record carries:
- permanent asset ID and source ID;
- name, description, source URL, owner/vendor, version, retrieval timestamp;
- asset kind and normalized capabilities;
- licence, usage restrictions, provenance, integrity hash;
- supported platforms, runtime, hardware, dependencies, APIs, interfaces;
- required permissions, secrets, data classes, network access, trust boundary;
- maintenance signals, security findings, known limitations;
- candidate placements, fit scores, conflicts, duplicates, complements;
- lifecycle state, evidence links, evaluator, decision history.

## Placement score (0–100)
- Functional alignment: 25
- Interface and data compatibility: 15
- Complementarity / capability gain: 15
- Dependency and runtime compatibility: 10
- Security and trust-boundary fit: 15
- Licence and provenance clarity: 10
- Maintenance and supportability: 5
- Resource and operational fit: 5

Hard blockers override score: incompatible licence, malicious or unverifiable source, critical security issue, prohibited data handling, untrusted execution boundary, or unresolved dependency conflict. A high score is a recommendation, not approval.

## Automatic routing
- Existing owner found: route to that engine/system and its responsibility layer.
- Multiple owners found: create a cross-division placement proposal and preserve independent governance.
- No owner found: create a proposed registry entry with a permanent candidate ID.
- Security/provenance uncertain: quarantine for review.
- Duplicate: link to canonical asset and retain source provenance.
- Complement: attach as a candidate dependency or interoperable capability, not a forced merge.

## Governance
Discovery ≠ permission. Extraction ≠ approval. Placement ≠ integration. Integration ≠ deployment. Preserve independent identity, Double Independent Governance, secure interoperability, Double-Layer Fusion, and recursive evolution. No asset can rewrite its own permissions, governance, or registry status.

## Validation
Every proposed placement passes nine gates: identity/provenance; licence; security; dependency/conflict; interface/data compatibility; architecture fit; operational/resource fit; independent governance/authorization; reproducible tests and evidence. Failed gates block integration and record the reason.
