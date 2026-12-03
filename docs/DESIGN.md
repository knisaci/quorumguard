# QuorumGuard v0.1 design

Experimental, not ready for deployment or submission.

## Differentiation
Source inspection of Penumbra IntentLock shows a policy judgement with optional nonce burned at grant time, mutable owner policy and no separate consumption-time web evidence check. SemanticDiffLedger versions material changes; CanaryTripwire flips a sticky alert and optionally emits a callback; ConstitutionalContract gates amendments. QuorumGuard instead binds an immutable policy and exact action to a designated consumer, agrees on evidence bytes at assessment and independently fetches again at consumption. A changed digest terminally invalidates the capability. This is incremental differentiation, not a claim of unique prior art.
Sources: https://github.com/luch91/penumbra/tree/main/contracts ; see CHARTER.md for prior projects. Existing project READMEs were reviewed, not their complete source.

## State machine
PENDING -> APPROVED only after strict consensus on PASS and digest.
PENDING -> PENDING on FAIL, UNCLEAR, FETCH_FAILED.
APPROVED -> CONSUMED only by designated consumer with identical action and independently agreed identical digest.
APPROVED -> STALE on agreed changed digest (terminal).
APPROVED -> APPROVED on agreed fetch failure (no consumption).
PENDING/APPROVED -> REVOKED by owner.
No terminal state can be reset. One deployment per capability. No asset custody or external action execution.

## Threat model and limits
- Exact string binding, not semantic equivalence of executable payloads.
- Owner sets terms and URL and can revoke; caller must trust that choice. HTTPS prefix alone is not a complete URL security policy; review before deployment.
- The source may lie, serve selective content, redirect, or change after consumption. Consensus is not proof of objective truth. Prompt injection remains a risk.
- Byte equality is deliberately conservative: harmless edits also invalidate. No wall-clock expiry, source freshness guarantee, or prevention of replay across deployments.
- No external action is executed or made atomic with consumption. A downstream application must verify finalized receipt, correct contract identity, action and consumer, and implement its own idempotency. Do not treat an APPROVED read as authority to execute.
- Model/fetch disagreement can prevent consensus. No availability guarantee. Size limit is after retrieval, not a network transfer bound.
- No claim of production security.

## API references
https://docs.genlayer.com/developers/intelligent-contracts/equivalence-principle
https://docs.genlayer.com/developers/intelligent-contracts/features/web-access
https://docs.genlayer.com/developers/intelligent-contracts/examples/snippets

## Required tests before deployment
Owner-only assessment and revocation; consumer-only consumption; action mismatch; PASS/FAIL/UNCLEAR and malformed model output; non-200, invalid UTF-8 and oversized evidence; same bytes; changed bytes; fetch outage and retry; replay; terminal states; disagreement rollback on actual network. Verify SDK ABI, lint and runner compatibility. Use synthetic fixtures and no real assets. Record finalized receipts and source digest.
