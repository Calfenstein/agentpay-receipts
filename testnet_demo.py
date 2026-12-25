"""Real Stellar testnet demo for AgentPay Receipts (zero cost, ephemeral keys).

Flow: generate payer+payee keypairs in memory (secrets never saved or printed),
fund both via friendbot, anchor an intent-receipt hash in the payment memo
(HashMemo), submit a 0.5 XLM payment via Horizon testnet, then append a
settlement receipt carrying the real tx hash. Writes testnet-result.json
with only public data (public keys, tx hash, receipts).
Requires: pip install stellar-sdk
"""
import json
import urllib.request

from stellar_sdk import Asset, Keypair, HashMemo, Network, Server, TransactionBuilder

from agentpay import ReceiptChain

HORIZON = "https://horizon-testnet.stellar.org"


def fund(public_key):
    # Friendbot rejects the default Python-urllib User-Agent with 403;
    # a browser-like UA is required (verified 2026-12-25).
    req = urllib.request.Request(
        f"https://friendbot.stellar.org/?addr={public_key}",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status


def main():
    payer, payee = Keypair.random(), Keypair.random()
    print("fund payer", fund(payer.public_key))
    print("fund payee", fund(payee.public_key))

    chain = ReceiptChain(budget_xlm=2.0)
    intent = chain.add(payer.public_key, payee.public_key, 0.5, "api:demo-scrape",
                       tx_hash="intent-anchored-in-memo")

    server = Server(HORIZON)
    account = server.load_account(payer.public_key)
    tx = (
        TransactionBuilder(account, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
        .append_payment_op(payee.public_key, Asset.native(), "0.5")
        .add_memo(HashMemo(bytes.fromhex(intent["hash"])))
        .set_timeout(60)
        .build()
    )
    tx.sign(payer)
    resp = server.submit_transaction(tx)
    tx_hash = resp["hash"]
    print("tx", tx_hash, "ledger", resp.get("ledger"))

    chain.add(payer.public_key, payee.public_key, 0.0, "settlement",
              tx_hash=tx_hash)
    result = {
        "network": "stellar-testnet",
        "payer": payer.public_key,
        "payee": payee.public_key,
        "amount_xlm": 0.5,
        "tx_hash": tx_hash,
        "explorer": f"https://stellar.expert/explorer/testnet/tx/{tx_hash}",
        "memo_hash": intent["hash"],
        "receipts": chain.chain,
        "verified": chain.verify(),
    }
    with open("testnet-result.json", "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps({k: result[k] for k in ("tx_hash", "explorer", "verified")}, indent=2))


if __name__ == "__main__":
    main()
