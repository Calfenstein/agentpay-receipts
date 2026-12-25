import copy, json
from agentpay import ReceiptChain, verify_receipts, verify_export, budget_guard, _hash, GENESIS

def make():
    c=ReceiptChain(budget_xlm=2.0)
    c.add("agent:calfenstein","api:firecrawl",0.5,"scrape",tx_hash="tx1")
    c.add("agent:calfenstein","api:llm",1.2,"inference",tx_hash="tx2")
    return c

def test_chain_verifies():
    assert make().verify() is True

def test_tamper_detected():
    c=make(); bad=copy.deepcopy(c.chain); bad[0]["amount_xlm"]=99
    assert verify_receipts(bad) is False

def test_reorder_detected():
    c=make(); assert verify_receipts(list(reversed(c.chain))) is False

def test_budget_guard_blocks_overspend():
    c=make()
    try:
        c.add("agent:calfenstein","api:x",1.0,"call")
        assert False, "should have raised"
    except ValueError:
        pass
    assert budget_guard(spent=1.7, amount=0.3, budget=2.0) is True
    assert budget_guard(spent=1.7, amount=0.31, budget=2.0) is False

def test_export_roundtrip():
    c=make(); data=json.loads(c.export_json())
    assert verify_receipts(data["receipts"]) is True
    assert data["total_xlm"]==1.7 and data["count"]==2

def test_deletion_detected():
    c=ReceiptChain(budget_xlm=5.0)
    for i in range(3): c.add("agent:calfenstein",f"api:{i}",0.5,"call",tx_hash=f"tx{i}")
    assert verify_receipts([c.chain[0],c.chain[2]]) is False

def test_negative_amount_refused():
    c=ReceiptChain()  # no budget: validation must still apply
    try:
        c.add("agent:calfenstein","api:x",-1.0,"call"); assert False
    except ValueError:
        pass

def test_export_metadata_tamper_detected():
    data=json.loads(make().export_json())
    assert verify_export(data)==(True,[])
    for key,bad in [("total_xlm",0.1),("count",1),("budget_xlm",1.0)]:
        tampered=copy.deepcopy(data); tampered[key]=bad
        ok,problems=verify_export(tampered)
        assert ok is False and problems, (key,problems)

def test_nonfinite_and_bool_amounts_refused():
    c=ReceiptChain(budget_xlm=5.0)
    for bad in [float("nan"), float("inf"), True, "0.5"]:
        try:
            c.add("agent:x","api:y",bad,"call"); assert False, bad
        except ValueError:
            pass
    assert budget_guard(0, float("nan"), 5.0) is False

def test_blank_fields_refused():
    c=ReceiptChain()
    for args in [("","api:y",0.1,"call"),("agent:x"," ",0.1,"call"),("agent:x","api:y",0.1,"")]:
        try:
            c.add(*args); assert False, args
        except ValueError:
            pass

def test_malformed_receipts_fail_not_crash():
    assert verify_receipts("nope") is False
    assert verify_receipts([None]) is False
    assert verify_receipts([{"seq":0}]) is False
    ok,problems=verify_export({"receipts":[{"amount_xlm":"x"}],"count":1,"total_xlm":0,"verified":True})
    assert ok is False and problems

def test_settlement_zero_amount_allowed():
    c=ReceiptChain(budget_xlm=1.0)
    c.add("agent:x","api:y",1.0,"call",tx_hash="intent")
    c.add("agent:x","api:y",0.0,"settlement",tx_hash="real-tx-hash")
    assert c.verify() is True and c.total_xlm==1.0

def test_exact_budget_boundary():
    c=ReceiptChain(budget_xlm=2.0)
    c.add("agent:x","api:y",2.0,"call")
    assert c.verify() is True


def _forged(**over):
    r={"seq":0,"payer":"agent:x","payee":"api:y","amount_xlm":0.5,"api":"call","tx":"tx1","ts":1,"prev":GENESIS}
    r.update(over); r["hash"]=_hash(r); return r

def test_forged_semantics_rejected_despite_valid_hash():
    # Hash is recomputed correctly in every case; shape must still fail.
    for bad in [_forged(amount_xlm=-100.0), _forged(amount_xlm=True),
                _forged(amount_xlm=float("nan")), _forged(payer=""),
                _forged(tx=" "), _forged(ts=-1), _forged(ts=True)]:
        assert verify_receipts([bad]) is False, bad
    neg=_forged(amount_xlm=-100.0)
    ok,problems=verify_export({"receipts":[neg],"count":1,"total_xlm":-100.0,"budget_xlm":2.0,"verified":True})
    assert ok is False and problems

def test_malformed_export_fails_not_crash():
    for bad in [[], "nope", None, 42]:
        ok,problems=verify_export(bad)
        assert ok is False and problems
    data=json.loads(make().export_json()); data["budget_xlm"]="2"
    ok,problems=verify_export(data)
    assert ok is False and problems

if __name__=="__main__":
    for name,fn in sorted(dict(globals()).items()):
        if name.startswith("test_"): fn(); print("ok",name)
    print("ALL TESTS PASSED")
