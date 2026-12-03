# STARWIRE × UNIVERSAL ENGINE / ENGINEER — Intrinsic Integration Contract

**Document status:** Architecture specification committed to the STARWIRE feature branch.  
**Implementation status:** Specification only. It does not claim that production integrations, autonomous acquisition, or production-safe crawling are implemented.  
**Canonical parent:** U.N.I.V.E.R.S.A.L. E.N.G.I.N.E. / E.N.G.I.N.E.E.R.  
**STARWIRE identity:** Preserved as the governed discovery, source-observation, ingestion, and capability-extraction capability within the canonical ENGINEER.

## 1. Purpose and architectural position

STARWIRE is not a separate parent system, competing platform, or independent authority. It is an intrinsic ENGINEER capability. Its purpose is to discover potentially useful assets and opportunities, collect permitted evidence, structure observations, extract useful capability information, and submit evidence-bearing candidates to the appropriate ENGINEER governance path.

STARWIRE retains its own name, internal identity, capability map, provenance, version history, and specialised operating methods. Integration does not erase STARWIRE's identity or transfer authority it does not possess.

The existing nine crawler capabilities, nine importer capabilities, and nine SYPHON extraction capabilities remain distinct capability families under STARWIRE. SYPHON remains the extraction family; STARWIRE is the encompassing discovery and ingestion capability.

## 2. Intrinsic Universal Signature Reconstruction (USR)

Universal Signature Reconstruction is a permanent, perpetual, fundamentally intrinsic ENGINEER invariant. It applies to every successfully extracted and legitimately obtainable asset incorporated into ENGINEER, including software, repositories, models, agents, tools, data structures, methods, designs, documentation, infrastructure capabilities, and future asset classes.

For each such asset, the system must:

1. Preserve source identity, creator attribution, provenance, acquisition route, licence, terms, obligations, integrity evidence, and recoverable lineage.
2. Deconstruct and assess its actual functions, methods, dependencies, interfaces, strengths, limitations, risks, and potential uses.
3. Reconstruct or re-express its useful capabilities in the applicable ENGINEER Universal Signature architecture—not merely relabel, patch, or cosmetically upgrade the source.
4. Preserve an auditable relationship between the original asset and the ENGINEER-native expression, including version history and rollback/recovery information.
5. Identify useful, alternative, complementary, and combinatorial applications; proposed combinations remain subject to compatibility, rights, safety, and governance checks.
6. Reassess and synchronise the ENGINEER-native expression as the canonical architecture evolves.

USR does not override intellectual-property rights, licences, source terms, privacy, safety, or security. Where rights or technical constraints prevent reconstruction, ENGINEER must use a lawful compatible adapter, clean-room reimplementation where appropriate, or other compliant alternative. It must not falsely claim ownership or permission.

Automatic intrinsic asset incorporation is not permission for execution, deployment, privilege escalation, production access, or unrestricted integration. Unsafe or unverified assets may be recorded in a preserved, restricted, or isolated state. Their status and limitations must remain explicit. No unsafe transformation is forced merely to satisfy a reconstruction target.

USR must not be silently removed, weakened, made optional, bypassed, or superseded by ordinary upgrades, migrations, refactors, fusions, or derivative products. Implementation details may improve, but the invariant itself remains.

## 3. STARWIRE operating boundary

STARWIRE may discover, collect permitted observations, import bounded data, extract metadata/text/structured fields, deduplicate observations, retain evidence, classify candidates, and recommend further evaluation.

STARWIRE must not independently:
- declare a candidate approved, trusted, acquired, verified, or production-ready;
- treat public accessibility as a licence or permission to reuse;
- bypass authentication, paywalls, robots policies, rate limits, access controls, or source terms;
- execute downloaded code, scripts, macros, packages, or model artefacts;
- grant itself or another agent new privileges;
- write directly to a governed acquisition register as an approved asset;
- represent a guessed valuation, licence, capability, or compatibility finding as verified fact.

The existing `discovered_unverified` state is a valid initial candidate state, not a final disposition.

## 4. Governed lifecycle and hand-off

The STARWIRE-to-ENGINEER lifecycle is:

1. **Discovered** — a source or opportunity is identified.
2. **Observed** — a permitted observation is captured with timestamp, source, collection method, and evidence reference.
3. **Structured** — import and extraction produce a candidate record without changing its unverified status.
4. **Proposed** — STARWIRE submits the candidate, provenance, rights information, restrictions, and evidence to the relevant evaluation path.
5. **Under evaluation** — AFI PRIME and applicable specialist capabilities assess utility, novelty, compatibility, licence, security, maintenance, dependencies, and risk.
6. **Independently verified** — evidence and test results are checked independently of the originating discovery process.
7. **Governance decision** — UAIE PRIME and the authorised governance process determine approval, rejection, deferral, isolation, or further investigation.
8. **Assimilation and USR** — legitimately obtainable assets are incorporated and reconstructed into ENGINEER-native form under the invariant, with original lineage preserved.
9. **Integration and monitoring** — only approved capabilities are connected to permitted environments and monitored for drift, risk, performance, and rights changes.
10. **Reassessment / evolution** — assets and their integrations are re-evaluated as ENGINEER, dependencies, sources, and applicable requirements change.

**Discovery ≠ permission. Observation ≠ acquisition. Acquisition ≠ approval. Approval ≠ production deployment.**

AFI PRIME retains its evaluation responsibility. UAIE PRIME retains applicable governance and verification authority. STARWIRE supplies evidence and recommendations; it does not usurp either role. The Universal Capability Acquisition Register records governed outcomes rather than raw discovery claims.

## 5. Required candidate and asset evidence

The candidate record should evolve to support, at minimum:

- permanent candidate identifier and schema version;
- source URL or source locator, source name, source type, and observation timestamp;
- collector identity/version and collection method;
- exact captured-payload digest, where lawful and technically available;
- separate extracted-content/summary digest where useful;
- durable evidence reference and integrity-verification result;
- creator/owner attribution and provenance lineage;
- licence, terms, permissions, restrictions, expiry/review date, and evidence for each determination;
- capability description and evidence-backed claims;
- dependencies, interfaces, compatibility findings, maintenance signals, and known limitations;
- security/privacy assessment and isolation requirements;
- lifecycle status, decision authority, decision evidence, and audit history;
- USR reconstruction status, ENGINEER-native identity/version, source-to-native mapping, and rollback reference.

Unknown values must remain explicitly unknown. The system must not fabricate missing provenance, permission, valuations, or verification.

## 6. Intrinsic interoperability and identity preservation

STARWIRE exchanges structured, versioned records through documented ENGINEER interfaces. Integration must support secure, permissioned interoperability without collapsing component identities or governance boundaries.

Each integrated capability retains:
- a stable identity and provenance;
- its own version and change history;
- declared inputs, outputs, dependencies, and permissions;
- explicit trust and execution boundaries;
- independent test evidence and health status;
- a traceable mapping to the ENGINEER-native capability that uses or reconstructs it.

Internal fusion and cross-system fusion must preserve independent identity, independent governance, secure interoperability, and recursive evolution. No interface or fusion operation may silently inherit broader privileges than the participating components were granted.

## 7. Security and production gates

The current reference crawler is not a production-safe network acquisition service. Before any production network connector is enabled, the implementation must demonstrate:

- connection-time destination enforcement or equivalent DNS pinning, plus egress-restricted worker isolation and outbound firewall policy;
- robots-policy evaluation and explicit source-specific terms/permission records;
- redirects disabled or independently revalidated against the full destination policy;
- protection against mixed public/private DNS answers, IPv4/IPv6 special ranges, DNS rebinding, and validation-to-connection time-of-check/time-of-use gaps;
- bounded concurrency, queue/back-pressure, per-source request budgets, timeouts, byte limits, and rate limits;
- secrets management, contactable collector identity, structured logs, monitoring, retention controls, and backup/restore;
- regression tests for redirects, denied robots rules, disallowed content types, oversized bodies, timeouts, DNS changes, mixed DNS answers, IPv6 cases, malformed input, and parser/resource exhaustion;
- independent security review and documented legal/terms review for each enabled source.

Host allowlisting is a technical boundary, not proof of source permission. A passing unit-test workflow validates only the tests that ran; it does not establish production readiness.

## 8. Product and derivative inheritance

Every product, service, platform, application, tool, agent, system, technology, commercial offering, derivative, spin-off, and deliverable created, developed, acquired, owned, operated, licensed, distributed, or released under the ENGINEER ecosystem must express the applicable Universal Signature.

Products retain their distinct identity, purpose, user experience, and legitimate constraints while inheriting the relevant architecture, engineering, intelligence, security, governance, interoperability, and evolutionary standards. USR and its perpetual protection apply throughout the product lifecycle.

## 9. Verification and acceptance criteria

This integration contract is considered implemented only when evidence demonstrates all of the following:

- STARWIRE is represented in the canonical ENGINEER architecture and capability register without creating a competing parent system.
- Its nine crawler, nine importer, and nine SYPHON capability families have stable identifiers, documented contracts, and tested ownership boundaries.
- Candidate records preserve source lineage and distinguish raw evidence hashes from derived-content hashes.
- The governed lifecycle and AFI PRIME / UAIE PRIME hand-offs are enforced by code and tests, not documentation alone.
- USR is enforced as a persistent invariant for every legitimately incorporated asset, with rights checks, source-to-native traceability, rollback, and explicit restricted/isolated states.
- Production source connectors remain disabled until their individual legal, policy, security, and operational gates pass.
- Independent verification confirms the implementation and its tests; unresolved limitations remain visible.

## 10. Current implementation truth

At the time this contract is added, the repository contains an initial Python reference implementation with capability registries, bounded local importers, SQLite observation storage, basic extraction primitives, a conservative allowlisted crawler, CLI, unit tests, and a GitHub Actions workflow.

The current workflow has a recorded successful run. This is evidence that the existing test suite passed in that run. It is not evidence that the production security gates above have passed, that source connectors are enabled, that USR is enforced in executable code, or that STARWIRE has been fully integrated into every ENGINEER register and runtime.

**Current disposition: architecture contract added; implementation and independent verification remain in progress.**
