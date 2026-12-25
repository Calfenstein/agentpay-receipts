# AgentPay Receipts

Verifiable payment receipts for AI agents on Stellar. An agent that pays for
APIs in XLM emits a tamper-evident, hash-chained receipt for every payment,
with a hard budget guard that refuses overspend **before** anything is signed.

Built for **Stellar Hacks: Full Orbit** (DoraHacks). Testnet only; no mainnet
funds, no secrets in this repo.

## Who it is for / why

Agents are starting to spend real money on APIs (x402 / MPP-style agent
payments are live on Stellar), but the owner gets no audit trail they can
verify after the fact: plain logs can be edited, reordered or deleted.
AgentPay makes each payment a receipt (payer, payee, amount, API, Stellar tx
hash, timestamp) chained to the previous one via SHA-256 over canonical JSON.
Anyone can verify the exported chain offline — tampering, reordering or
deleting a receipt breaks verification, and editing the export's summary
(count / total / budget) is caught too.

## How the Stellar anchor works

1. The agent creates an *intent* receipt and checks the budget guard.
2. The payment is submitted to Stellar with the intent receipt's hash in the
   transaction memo (`HashMemo`), anchoring the receipt on-chain.
3. A *settlement* receipt (amount 0 — proof, not a second payment) is
   appended carrying the real transaction hash.

Honest scope: the hash chain proves the receipt log was not altered after
the fact; the on-chain memo + tx hash tie a receipt to a real Stellar
payment. It does not prove an off-chain API delivered its result.

## How to run

No dependencies for the core demo (Python 3.10+ stdlib only):

```bash
python3 demo.py               # one-command demo: payments, budget refusal,
                              # export re-verified, tamper detected
python3 verify_cli.py export.json   # offline check of an export (exit 0/1)
python3 test_agentpay.py      # 15 tests, all passing
python3 agentpay.py           # raw 2-receipt chain as JSON (+ export.json)
```

Real Stellar testnet payment (free, ephemeral keys, friendbot-funded):

```bash
pip install -r requirements.txt   # stellar-sdk, only for this script
python3 testnet_demo.py           # 0.5 XLM testnet payment, receipt hash in
                                  # memo; writes testnet-result.json (public
                                  # data only: public keys, tx hash, receipts)
```

`testnet_demo.py` generates keypairs in memory (secrets are never saved or
printed), funds them with friendbot, and submits via Horizon testnet.
**Recorded testnet run (2026-12-25):** 0.5 XLM payment, intent-receipt hash
in the memo, settlement receipt carrying the real tx hash, chain verified.
Tx: `86b27345fb5bdc77d3e65db0fae3462c7669f67b896345bddd55677b22a60030`
Explorer: https://stellar.expert/explorer/testnet/tx/86b27345fb5bdc77d3e65db0fae3462c7669f67b896345bddd55677b22a60030

## Files

- `agentpay.py` — `ReceiptChain`, `budget_guard`, `verify_receipts`,
  `verify_export`, JSON export. Stdlib only.
- `demo.py` — one-command judge demo (offline).
- `test_agentpay.py` — 15 tests: verify, tamper, reorder, deletion, budget,
  boundary, negative/NaN/bool amounts, blank fields, malformed input,
  settlement receipt, export + metadata tamper.
- `verify_cli.py` — offline verifier for an exported chain (exit 0/1).
- `testnet_demo.py` — real Stellar testnet integration (Horizon + friendbot).
- `preflight.py` — local submission checks (files, tests, no secret material).

## Roadmap (not built, not claimed)

x402/MPP endpoint integration, per-API sub-budgets, signed receipts with the
agent's Stellar keypair, and a hosted verifier page.

MIT licensed. Author: Roger Bernad Junquera (calfenstein).
