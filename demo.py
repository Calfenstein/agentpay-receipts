#!/usr/bin/env python3
"""One-command judge demo (offline, stdlib only): python3 demo.py

Shows, in order: 1) two API payments receipted under a 2 XLM budget,
2) an overspend refused BEFORE signing, 3) export written to export.json
and re-verified, 4) a tampered copy failing verification.
For a real Stellar testnet payment with the receipt hash anchored in the
tx memo, run testnet_demo.py (needs `pip install stellar-sdk` + friendbot).
"""
import copy
import json

from agentpay import ReceiptChain, verify_export, verify_receipts


def main():
    chain = ReceiptChain(budget_xlm=2.0)
    chain.add("agent:calfenstein", "api:firecrawl", 0.5, "scrape", tx_hash="demo-tx-1")
    chain.add("agent:calfenstein", "api:llm", 1.2, "inference", tx_hash="demo-tx-2")
    print(f"[1] 2 payments receipted, total {chain.total_xlm} / 2.0 XLM, chain verifies: {chain.verify()}")

    try:
        chain.add("agent:calfenstein", "api:extra", 0.5, "call")
        print("[2] ERROR: overspend was not refused")
        return 1
    except ValueError as e:
        print(f"[2] overspend refused before signing: {e}")

    with open("export.json", "w") as f:
        f.write(chain.export_json())
    ok, problems = verify_export(json.load(open("export.json")))
    print(f"[3] export.json re-verified offline: {ok} {problems or ''}".rstrip())

    tampered = copy.deepcopy(chain.chain)
    tampered[0]["amount_xlm"] = 0.05  # quietly shrink a past payment
    print(f"[4] tampered copy verifies: {verify_receipts(tampered)} (must be False)")
    print("Next: python3 verify_cli.py export.json  |  python3 test_agentpay.py")
    return 0 if ok and not verify_receipts(tampered) else 1


if __name__ == "__main__":
    raise SystemExit(main())
