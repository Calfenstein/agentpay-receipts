#!/usr/bin/env python3
"""Submission preflight for Stellar AgentPay (deadline 2026-12-29 20:00 UTC).

Checks only local, verifiable things: required files present, test suite
green, demo output verifies, and no obvious secret material in files that
would go into a public repo. Prints PASS/FAIL per check and exits 1 on any
failure. It does not register, publish, or send anything.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Exactly the public-repo file list. SUBMISSION.md is internal (BUIDL draft +
# human checklist) and deliberately not published, so it is only checked
# when present locally -- preflight must pass inside the public repo too.
REQUIRED = ["agentpay.py", "verify_cli.py", "test_agentpay.py",
            "testnet_demo.py", "demo.py", "README.md",
            "LICENSE", "requirements.txt", "DEMO-OUTPUT.txt",
            "testnet-result.json", ".gitignore"]
# Stellar secret keys start with S + 55 base32 chars; also catch common labels.
SECRET_PATTERNS = [re.compile(r"\bS[A-Z2-7]{55}\b"),
                   re.compile(r"(?i)(secret[_ ]?key|private[_ ]?key)\s*[:=]\s*\S+")]


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def main():
    results = []
    for f in REQUIRED:
        results.append(check(f"file {f}", (HERE / f).is_file()))

    tests = subprocess.run([sys.executable, "test_agentpay.py"],
                           cwd=HERE, capture_output=True, text=True)
    results.append(check("test suite", tests.returncode == 0,
                         tests.stdout.strip().splitlines()[-1] if tests.stdout.strip() else tests.stderr.strip()[-120:]))

    demo = (HERE / "DEMO-OUTPUT.txt").read_text(errors="replace") if (HERE / "DEMO-OUTPUT.txt").is_file() else ""
    results.append(check("demo output verified", "re-verified offline: True" in demo and "tampered copy verifies: False" in demo))

    leaks = []
    for f in REQUIRED:
        p = HERE / f
        if not p.is_file():
            continue
        text = p.read_text(errors="replace")
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                leaks.append(f)
    results.append(check("no secret material in submission files", not leaks, ",".join(leaks)))

    # .gitignore must not exclude a required repo file: publishing with
    # `git add .` would silently drop it (testnet-result.json is the public
    # proof of the recorded payment and must ship).
    gi_path = HERE / ".gitignore"
    ignored = []
    if gi_path.is_file():
        patterns = [ln.strip() for ln in gi_path.read_text(errors="replace").splitlines()
                    if ln.strip() and not ln.strip().startswith("#")]
        ignored = [f for f in REQUIRED if f in patterns]
    results.append(check(".gitignore excludes no required file", not ignored,
                         ",".join(ignored)))

    sub_path = HERE / "SUBMISSION.md"
    if sub_path.is_file():
        sub = sub_path.read_text(errors="replace")
        results.append(check("SUBMISSION.md lists pending human steps",
                             "DoraHacks" in sub and "testnet" in sub.lower()))

    print("PREFLIGHT " + ("OK" if all(results) else "FAILED"))
    print("Still human-only: DoraHacks registration and public repo. Testnet tx recorded 2026-12-25.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
