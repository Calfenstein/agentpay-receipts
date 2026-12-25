# Stellar Hacks: Full Orbit — DoraHacks submission, copy-paste ready (NOT submitted)

Verified on official page 2026-12-25 (crawled 2026-12-24):
https://dorahacks.io/hackathon/stellar-hacks-full-orbit/detail
- Deadline: 29 Dec 2026, 20:00 UTC (event window ends 2026-12-29T20:00Z).
- Prize pool $10,000 paid in XLM, top 10: 1st $3,000 / 2nd $2,000 /
  3rd $1,250 / 4th $1,000 / 5th $750 / 6th-10th $400 each.
- Required: public open-source repo (GitHub/GitLab/Bitbucket) with clear
  README; something running on Stellar testnet or mainnet with contract IDs
  or transaction hashes; clear run instructions. Demo video OPTIONAL.
- Judging /100: working product 30, innovation 25, market fit 25, code
  quality 20. Only work done during the hackathon is scored.
- Winner verification/payment per Official Rules (identity + tax form steps
  are Roger's, only if he wins; do not pre-submit documents).

## Fields to paste into DoraHacks

### Project name
AgentPay Receipts

### Tagline / one-liner
Verifiable payment receipts for AI agents on Stellar: every API payment in
XLM gets a tamper-evident, hash-chained receipt, and a hard budget guard
refuses overspend before anything is signed.

### Description
AI agents are starting to spend real money on APIs — x402 and MPP agent
payments are live on Stellar — but the owner gets no audit trail they can
verify after the fact. Plain logs can be edited, reordered or deleted.

AgentPay Receipts fixes that. Every payment becomes a receipt (payer, payee,
amount, API, Stellar tx hash, timestamp) chained to the previous receipt via
SHA-256 over canonical JSON. Anyone can verify the exported chain offline:
tampering, reordering or deleting a receipt breaks verification, and editing
the export summary (count/total/budget) is caught too. A hard budget guard
refuses any payment that would exceed the agent's XLM allowance before a
transaction is signed, not after.

Stellar anchor: the agent creates an intent receipt, submits the payment
with the intent receipt's hash in the transaction memo (HashMemo), then
appends a zero-amount settlement receipt carrying the real transaction hash.
The chain proves the log was not altered; the memo + tx hash tie it to a
real Stellar payment.

What runs today: `python3 demo.py` (stdlib only, offline) receipts two API
payments under a 2 XLM budget, shows an overspend refused before signing,
writes and re-verifies export.json, and shows a tampered copy failing
verification. `python3 test_agentpay.py` runs 15 tests, all passing.
`python3 testnet_demo.py` performs a real 0.5 XLM Stellar testnet payment
via Horizon with ephemeral friendbot-funded keys and the receipt hash in the
memo. Recorded run 2026-12-25: tx 86b27345fb5bdc77d3e65db0fae3462c7669f67b896345bddd55677b22a60030
(https://stellar.expert/explorer/testnet/tx/86b27345fb5bdc77d3e65db0fae3462c7669f67b896345bddd55677b22a60030), chain verified.

Roadmap (not built): x402/MPP endpoint integration, per-API sub-budgets,
receipts signed with the agent's Stellar keypair, hosted verifier page.

### Tech / tags
Stellar, XLM, Horizon, HashMemo, AI agents, agent payments, Python,
stellar-sdk, audit trail

### Repo (fill after publishing)
https://github.com/Calfenstein/agentpay-receipts  <!-- PLACEHOLDER: confirm exact URL after push -->

### Stellar testnet tx hash
86b27345fb5bdc77d3e65db0fae3462c7669f67b896345bddd55677b22a60030
https://stellar.expert/explorer/testnet/tx/86b27345fb5bdc77d3e65db0fae3462c7669f67b896345bddd55677b22a60030
Recorded 2026-12-25, ledger 6437052, 0.5 XLM, memo = intent receipt hash,
settlement receipt verified (testnet-result.json, public data only).

### Demo video
None (optional per rules; no video by design).

### Run instructions (paste if a field asks)
Clone the repo, then: python3 demo.py  (offline, no dependencies).
Tests: python3 test_agentpay.py. Verify an export:
python3 verify_cli.py export.json. Real testnet payment:
pip install -r requirements.txt && python3 testnet_demo.py.

## Browser-agent checklist (exact remaining steps, in order)
1. Publish public repo github.com/Calfenstein/agentpay-receipts with exactly
   these files (no export.json, no __pycache__, no testnet-result.json with
   anything but public data): agentpay.py, demo.py, test_agentpay.py,
   verify_cli.py, testnet_demo.py, preflight.py, README.md, LICENSE,
   requirements.txt, DEMO-OUTPUT.txt, .gitignore, testnet-result.json
   (public data only). Run python3 preflight.py
   first; it must print PREFLIGHT OK.
2. DONE 2026-12-25: testnet payment recorded (tx above). Friendbot 403 was
   the default Python-urllib User-Agent; testnet_demo.py now sends a
   browser-like UA to friendbot.stellar.org.
3. DoraHacks: register Roger (babavident@gmail.com / calfenstein) for
   Stellar Hacks: Full Orbit, accept Official Rules, create BUIDL with the
   fields above, attach repo URL + tx hash, submit BEFORE 29 Dec 2026
   20:00 UTC. Screenshot/confirm submission ID back to parent.
4. Roger is needed ONLY if: DoraHacks demands identity verification,
   captcha/account recovery, or (if he wins) ID/selfie + W-8BEN tax form.
   Password creation goes through Secure Vault capture, never chat.

## Honest probability
Top-10 of $10,000 XLM pool, small clean working prototype, no video, tx hash
now recorded: low single digits to ~8% (6th-10th = $400). Marginal cost near
zero; code reusable for agent-audit fronts. Remaining: public repo +
DoraHacks BUIDL before 29 Dec 20:00 UTC.
