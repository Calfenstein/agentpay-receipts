"""Offline verifier for an AgentPay export: python3 verify_cli.py export.json

Exit 0 = chain + summary metadata verify. Exit 1 = problems printed.
Accepts either a full export dict or a bare receipts list.
"""
import json
import sys

from agentpay import verify_export, verify_receipts


def main(path):
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, list):
        ok = verify_receipts(data)
        print("verified" if ok else "FAILED: receipt chain does not verify")
        return 0 if ok else 1
    ok, problems = verify_export(data)
    if ok:
        print(f"verified: {data['count']} receipts, {data['total_xlm']} XLM total")
        return 0
    for p in problems:
        print(f"FAILED: {p}")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
