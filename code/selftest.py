"""Small invariants for the workbook. Run: python3 code/selftest.py"""

import subprocess
import sys


def run(script):
    out = subprocess.run([sys.executable, script], capture_output=True,
                         text=True, check=True).stdout
    return out


def main():
    uc = run("code/unit_cost.py")
    assert "BLENDED, ALL WORKFLOWS" in uc
    assert "cost per successful outcome" in uc
    ho = run("code/holdout.py")
    assert "CONTINUE" in ho and "minimum detectable effect" in ho
    did = run("code/did.py")
    assert "DiD estimate" in did and "pre-trend gap" in did
    rd = run("code/redeploy.py")
    assert "booking" not in rd.lower() or "booked cash" in rd
    sw = run("code/spend_watch.py")
    assert "FLAGGED: spend on one team-day" in sw
    tco = run("code/tco.py")
    assert "NPV" in tco and "payback" in tco
    dec = run("code/decide.py")
    assert "probability NPV > 0" in dec
    print("selftest: 7 scripts ran, invariants hold")


if __name__ == "__main__":
    main()
