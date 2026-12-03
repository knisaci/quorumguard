# Studio smoke test — experimental only

First verify the latest GitHub Actions workflow including GenVM check is green. No assets or real permissions.

Open https://studio.genlayer.com and create a Python Intelligent Contract using the exact source in contracts/quorum_guard.py. Compile before deploying. Use your Studio wallet address as consumer (same wallet as deployer for initial smoke test).

Constructor:
- consumer: your public Studio wallet address
- action: Release inspection record QG-001
- policy: The inspection record QG-001 must be completed and accepted, and its release authorized by the inspector.
- url: https://raw.githubusercontent.com/knisaci/quorumguard/db506f936cbec3beb66acda38db8d8c3bb7caa1a/fixtures/inspection-pass.txt

After deployment read status(): PENDING.
Call assess(): expected PASS; verify finalized state APPROVED and nonempty baseline.
Call consume with exact action: expected CONSUMED; verify finalized state.
Repeat consume: expected rejection. Capture receipt even if rejected.
Stop on unexpected result. Do not submit to Portal yet. Record contract address, transaction hashes, exact source commit and actual verdicts. No real assets or external actions.
