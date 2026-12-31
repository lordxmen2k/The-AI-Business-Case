"""Monte Carlo net present value and the go, hold or stop read.

Reads case_inputs.json, draws 10,000 three-year cases with a fixed seed,
and prints the distribution of NPV, the probability of a positive return,
the probability of meeting a twelve-month payback, the break-even values
and a recommendation.
"""

import random

from common import load_json, money, percentile, rule

DRAWS = 10000
SEED = 20261231


def npv_of(case, adoption_mult=1.0, j_mult=1.0, baseline=None,
           build=None, ai=None):
    b = case["baseline_cost_per_case"] if baseline is None else baseline
    a = case["ai_cost_per_case"] if ai is None else ai
    bld = case["build_cost"] if build is None else build
    flows = [-(bld + case["change_cost"])]
    for y in case["years"]:
        ad = min(0.98, y["adoption"] * adoption_mult)
        saved = y["volume"] * ad * (b - a) * y["j_factor"] * j_mult
        flows.append(saved - case["annual_subscription"])
    return sum(cf / ((1.0 + case["discount_rate"]) ** t)
               for t, cf in enumerate(flows))


def bisect(fn, lo, hi, tol=1e-6):
    flo = fn(lo)
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        fm = fn(mid)
        if abs(fm) < tol or hi - lo < tol:
            return mid
        if (flo < 0) == (fm < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main():
    case = load_json("case_inputs.json")
    rng = random.Random(SEED)
    npvs = []
    pay1 = 0
    pay3 = 0
    for _ in range(DRAWS):
        vol_mult = rng.lognormvariate(0.0, 0.08)
        build = case["build_cost"] * rng.lognormvariate(0.0, 0.16)
        change = max(0.0, rng.gauss(case["change_cost"],
                                    0.22 * case["change_cost"]))
        sub = max(0.0, rng.gauss(case["annual_subscription"],
                                 0.12 * case["annual_subscription"]))
        baseline = max(4.0, rng.gauss(case["baseline_cost_per_case"], 0.65))
        ai = max(0.5, rng.gauss(case["ai_cost_per_case"], 0.30))
        rate = min(0.16, max(0.06, rng.gauss(case["discount_rate"], 0.015)))
        haircut = 0.85 if rng.random() < case["salvage_risk_pct"] / 100.0 else 1.0
        flows = [-(build + change)]
        for y in case["years"]:
            ad = min(0.98, max(0.0, rng.gauss(y["adoption"], 0.06)))
            jf = min(1.05, max(0.35, rng.gauss(y["j_factor"], 0.08)))
            vol = y["volume"] * vol_mult
            saved = vol * ad * (baseline - ai) * jf * haircut
            flows.append(saved - sub)
        npvs.append(sum(cf / ((1.0 + rate) ** t)
                        for t, cf in enumerate(flows)))
        cum = flows[0]
        if cum >= 0:
            pay1 += 1
        else:
            cum += flows[1]
            if cum >= 0:
                pay1 += 1
        cum = sum(flows)
        if cum >= 0:
            pay3 += 1

    base = npv_of(case)
    positive = sum(1 for x in npvs if x > 0) / DRAWS
    mean = sum(npvs) / DRAWS

    import pathlib
    outdir = pathlib.Path(__file__).resolve().parent / "output"
    outdir.mkdir(exist_ok=True)
    (outdir / "npv_draws.csv").write_text(
        "npv\n" + "\n".join("%.2f" % x for x in npvs) + "\n", encoding="utf-8")

    print("DECISION SIMULATION  (case_inputs.json, %d draws, seed %d)" % (
        DRAWS, SEED))
    print(rule("="))
    print("  base-case NPV at %.0f%%   %s" % (
        case["discount_rate"] * 100.0, money(base, 0)))
    print("  E[NPV]                 %s" % money(mean, 0))
    print("  P10 / P50 / P90        %s / %s / %s" % (
        money(percentile(npvs, 0.10), 0),
        money(percentile(npvs, 0.50), 0),
        money(percentile(npvs, 0.90), 0)))
    print("  probability NPV > 0    %.1f%%" % (100 * positive))
    print("  probability payback <= 1 year   %.1f%%" % (100 * pay1 / DRAWS))
    print("  probability payback <= 3 years  %.1f%%" % (100 * pay3 / DRAWS))
    print(rule("-"))
    print("BREAK-EVEN (all other inputs at base)")
    be_base = bisect(lambda v: npv_of(case, baseline=v), 0.0, 50.0)
    be_build = bisect(lambda v: npv_of(case, build=v), 0.0, 2000000.0)
    be_adopt = bisect(lambda v: npv_of(case, adoption_mult=v), 0.02, 3.0)
    be_j = bisect(lambda v: npv_of(case, j_mult=v), 0.05, 3.0)
    print("  baseline cost per successful outcome where NPV = 0   %s" %
          money(be_base))
    print("  build cost where NPV = 0                             %s" %
          money(be_build, 0))
    print("  adoption multiplier where NPV = 0                    %.2f" %
          be_adopt)
    print("  realisation (j) multiplier where NPV = 0             %.2f" % be_j)
    print(rule("-"))
    if positive >= 0.85:
        rec = "GO, with a stop clause and a priced exit."
    elif positive >= 0.60:
        rec = "GATED PILOT: buy information before the full commitment."
    else:
        rec = "HOLD or STOP: the distribution does not support the spend."
    print("  READ: " + rec)
    print("  The probability of meeting a 12-month payback is %.1f%%, against"
          % (100 * pay1 / DRAWS))
    print("  an expected payback of about two years. Negotiate the hurdle,")
    print("  not the forecast.")
    print(rule("="))


if __name__ == "__main__":
    main()
