# Universal Signature Reconstruction: legacy evidence reader

Every Universal Engine intake and release should pass Universal Signature
Reconstruction: preserve identity, provenance and rights; rebuild into the
canonical architecture; validate CLEAN, COMPATIBLE and SAFE; record the
decision. Unsupported material remains reference-only or on hold. Passing
component tests alone does not confer installation or placement approval.

This increment implements that rule for the six preserved ALLSPARX snapshots
only. Run `node tools/universal-signature/review-legacy.mjs` to check committed
snapshot identities against the pinned review without running any old code.
New, removed or changed snapshots fall back to HOLD. It is not an automatic
reconstruction engine for arbitrary code and is not enforced by other runtimes.

The first native adapter reads the historical ALLSPARX export format and verifies
a detached Ed25519 checkpoint. It makes no network calls, installs nothing,
requires no secrets, and outputs digest-only results. It does not replace
AFI PRIME's ledger or feed legacy events into it. The original encoding and
field order are preserved for compatibility. Original licence and attribution:
[LICENSE.source](LICENSE.source).

```sh
node packages/legacy-evidence/src/verify.mjs EXPORT.json CHECKPOINT.json TRUSTED-PUBLIC.pem genesis
node --test packages/legacy-evidence/test/*.test.mjs
```

Use `genesis` only for an independently confirmed first checkpoint. Otherwise
supply the independently held SHA-256 of the previous signed checkpoint.
Obtain the trusted Ed25519 public key independently of the export. The result
means only that the export matches the supplied trusted anchor, not that
historical events were true or that the data came from a live deployment.
No production export or real operational trust anchor was tested.

Sources in Engine draft PR #35 at
`00ba1a63df96a6900eca4e0669363722749773d9`:
`extractions/quarantine/syphon-evidence-and-pipeline/verify-evidence-export.mjs`
and
`extractions/quarantine/syphon-full-gateway-checkpoints/scripts/evidence-checkpoint.mjs`.
Both trace to ALLSPARX revision `91f0680f4d6828bf4374423a7abc49e7c0a28509`.
Original gateway, auth, providers, CI workflows, signing and other code remain
inactive and unchanged.
