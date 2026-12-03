# QuorumGuard — development charter

Status: research/design; not deployed or submission-ready.

## Objective
Build reusable GenLayer primitives for action authorization after evidence consensus, rather than another standalone fact oracle.

## Prior art (documentation-level review)
- https://github.com/knisaci/EvidenceBound — fixed-schema claim adjudication.
- https://github.com/knisaci/CrossSourceAttestation — two-source semantic standard.
- https://github.com/knisaci/OfficialNoticeMatcher — event presence.
- https://github.com/knisaci/PublicEvidenceDispute — dispute settlement.
- https://github.com/knisaci/MilestoneDeliveryClaim — milestone settlement.
- https://github.com/knisaci/two-source-claim-resolver — binary claim and escrow.
- https://github.com/luch91/penumbra/blob/main/CONTRACTS.md — 20 primitives; especially review IntentLock, SemanticDiffLedger, ConstitutionalContract, MirrorAudit, ProvenanceAttestor and CanaryTripwire before implementation.

## Candidate flagship
Evidence-bound, single-use action capability: bind an immutable policy, action payload, intended consumer, evidence manifest and validity conditions. Independently evaluate evidence using GenLayer consensus, then enforce deterministic consumption and revocation rules. Consider atomic verification/consumption and explicitly distinguish network finality from application state. No asset custody in first release.

## Acceptance gates
1. Full relevant source review and documented differentiation; change direction if overlap is material.
2. Verify current SDK/runner APIs against official documentation.
3. Define threat model and state machine before implementation.
4. Tests for malformed input, contradictory evidence, fetch failure, authorization binding, unauthorized consumption, replay, revocation and stale evidence.
5. GenVM lint and direct tests; independent review.
6. StudioNet deployment and finalized positive/negative transaction receipts, exact deployed source and constructor arguments.
7. Publish honest limitations and reproducible instructions. No claims of production security or guaranteed points.

Do not submit until all applicable gates are met. Start with one strong primitive; expand only if each additional contract contributes a distinct reusable mechanism.
