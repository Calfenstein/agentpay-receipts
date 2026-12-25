"""AgentPay Receipts: an AI agent pays for APIs with Stellar and emits a
verifiable hash-chained receipt for every payment.

Problem: agents spending money on APIs leave no audit trail a human (or
another agent) can check after the fact. AgentPay wraps each payment in a
receipt chained to the previous one (SHA-256 over the canonical JSON), so
any tampering, reordering or deletion breaks verification. A hard budget
guard refuses payments that would exceed the agent's allowance before any
transaction is signed.

Stellar fit: payments settle in seconds for fractions of a cent, the memo
field can carry the receipt hash on-chain, and testnet lets anyone replay
the demo for free. The chain logic here is network-agnostic; `tx_hash`
links each receipt to its Stellar transaction once submitted via Horizon.
"""
import hashlib
import json
import math
import time

GENESIS = "0" * 64


def _hash(receipt):
    payload = {k: v for k, v in receipt.items() if k != "hash"}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def budget_guard(spent, amount, budget):
    """True if spending `amount` stays within `budget` (XLM)."""
    return all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in (spent,amount,budget)) and amount >= 0 and spent + amount <= budget + 1e-9  # 0 = settlement proof, not a payment


def _valid_receipt(r, seq, prev):
    """Semantic checks a recomputed hash alone cannot provide: a forged
    chain can carry negative/bool/NaN amounts or blank parties and still
    hash correctly, so verification must reject those shapes outright."""
    if not isinstance(r, dict):
        return False
    if r.get("seq") != seq or isinstance(r.get("seq"), bool):
        return False
    if r.get("prev") != prev:
        return False
    amount = r.get("amount_xlm")
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        return False
    if not math.isfinite(amount) or amount < 0:
        return False
    if not all(isinstance(r.get(k), str) and r[k].strip()
               for k in ("payer", "payee", "api", "tx")):
        return False
    ts = r.get("ts")
    if isinstance(ts, bool) or not isinstance(ts, int) or ts < 0:
        return False
    h = r.get("hash")
    if not isinstance(h, str) or len(h) != 64:
        return False
    try:
        int(h, 16)
    except ValueError:
        return False
    return _hash(r) == h


def verify_receipts(receipts):
    """Verify an exported receipt list: shape, linkage, hashes and order."""
    if not isinstance(receipts, list):
        return False
    prev = GENESIS
    for i, r in enumerate(receipts):
        if not _valid_receipt(r, i, prev):
            return False
        prev = r["hash"]
    return True


def verify_export(data):
    """Verify a full export dict, including its summary metadata.

    Returns (ok, problems). Catches edits to count/total/budget that leave
    the receipt chain itself untouched, which verify_receipts alone cannot.
    """
    problems = []
    if not isinstance(data, dict):
        return False, ["export is not an object"]
    receipts = data.get("receipts")
    if not isinstance(receipts, list):
        return False, ["missing receipts list"]
    if not verify_receipts(receipts):
        problems.append("receipt chain does not verify (tamper/reorder/deletion)")
    if data.get("count") != len(receipts):
        problems.append("count does not match receipts")
    try:
        total = round(sum(float(r.get("amount_xlm", 0)) for r in receipts if isinstance(r, dict)), 7)
    except (TypeError, ValueError):
        return False, ["amount_xlm is not numeric"]
    if data.get("total_xlm") != total:
        problems.append("total_xlm does not match receipts")
    budget = data.get("budget_xlm")
    if budget is not None and (isinstance(budget, bool)
                               or not isinstance(budget, (int, float))
                               or not math.isfinite(budget) or budget < 0):
        problems.append("budget_xlm is not a valid amount")
    elif budget is not None and total > budget + 1e-9:
        problems.append("total_xlm exceeds budget_xlm")
    if data.get("verified") is not True and not problems:
        problems.append("export does not claim verified=true")
    return not problems, problems


class ReceiptChain:
    def __init__(self, budget_xlm=None):
        self.chain = []
        self.budget_xlm = budget_xlm

    @property
    def total_xlm(self):
        return round(sum(r["amount_xlm"] for r in self.chain), 7)

    def add(self, payer, payee, amount_xlm, api, tx_hash=None, ts=None):
        if isinstance(amount_xlm, bool) or not isinstance(amount_xlm, (int, float)) or not math.isfinite(amount_xlm):
            raise ValueError("amount_xlm must be a finite number")
        if amount_xlm < 0:
            raise ValueError("amount_xlm must be >= 0")
        if not all(isinstance(x, str) and x.strip() for x in (payer, payee, api)):
            raise ValueError("payer, payee and api are required non-empty strings")
        if tx_hash is not None and not (isinstance(tx_hash, str) and tx_hash.strip()):
            raise ValueError("tx_hash must be a non-empty string")
        if self.budget_xlm is not None and not budget_guard(
            self.total_xlm, amount_xlm, self.budget_xlm
        ):
            raise ValueError(
                f"budget guard: {self.total_xlm}+{amount_xlm} XLM exceeds "
                f"allowance {self.budget_xlm} XLM; payment refused before signing"
            )
        prev = self.chain[-1]["hash"] if self.chain else GENESIS
        r = {
            "seq": len(self.chain),
            "payer": payer,
            "payee": payee,
            "amount_xlm": amount_xlm,
            "api": api,
            "tx": tx_hash or "testnet-pending",
            "ts": int(time.time()) if ts is None else int(ts),
            "prev": prev,
        }
        r["hash"] = _hash(r)
        self.chain.append(r)
        return r

    def verify(self):
        return verify_receipts(self.chain)

    def export_json(self):
        return json.dumps(
            {
                "receipts": self.chain,
                "count": len(self.chain),
                "total_xlm": self.total_xlm,
                "budget_xlm": self.budget_xlm,
                "verified": self.verify(),
            },
            indent=2,
        )


if __name__ == "__main__":
    c = ReceiptChain(budget_xlm=2.0)
    c.add("agent:calfenstein", "api:firecrawl", 0.5, "scrape", tx_hash="demo-tx-1")
    c.add("agent:calfenstein", "api:llm", 1.2, "inference", tx_hash="demo-tx-2")
    with open("export.json", "w") as f:
        f.write(c.export_json())
    print(c.export_json())
    print("verify", c.verify(), "-> export.json written; check it with: python3 verify_cli.py export.json")
