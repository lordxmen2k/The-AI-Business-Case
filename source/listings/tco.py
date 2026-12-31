"""Three-year total cost of ownership, ROI, NPV and payback.

Reads case_inputs.json. Prints the cash profile year by year, the
hurdle-rate test, the audit-haircut case and a sensitivity grid.
"""

from common import load_json, money, pct, rule, table


def cash_profile(case, adoption_mult=1.0, j_mult=1.0, haircut=1.0,
                 discount=None):
    r = case["discount_rate"] if discount is None else discount
    flows = [-(case["build_cost"] + case["change_cost"])]
    gross = [0.0]
    for y in case["years"]:
        served = y["volume"] * min(0.98, y["adoption"] * adoption_mult)
        saved = served * (case["baseline_cost_per_case"]
                          - case["ai_cost_per_case"])
        saved *= y["j_factor"] * j_mult * haircut
        gross.append(saved)
        flows.append(saved - case["annual_subscription"])
    npv = sum(cf / ((1.0 + r) ** t) for t, cf in enumerate(flows))
    invested = case["build_cost"] + case["change_cost"] + \
        3 * case["annual_subscription"]
    net = sum(gross[1:]) - invested
    roi = net / invested
    cum = 0.0
    payback = None
    prev = 0.0
    for t, cf in enumerate(flows):
        prev = cum
        cum += cf
        if cum >= 0.0 and payback is None:
            if t == 0:
                payback = 0.0
            else:
                payback = (t - 1) + (-prev) / (cf if cf else 1.0)
    return flows, gross, npv, roi, payback, r


def main():
    case = load_json("case_inputs.json")
    flows, gross, npv, roi, payback, r = cash_profile(case)

    print("THREE-YEAR CASH PROFILE  (%s)" % case["name"])
    print(rule("="))
    print("Discount rate %.1f%%   adoption %.0f%%/%.0f%%/%.0f%%   "
          "j-factor %.2f/%.2f/%.2f" % (
              r * 100.0, case["years"][0]["adoption"] * 100.0,
              case["years"][1]["adoption"] * 100.0,
              case["years"][2]["adoption"] * 100.0,
              case["years"][0]["j_factor"], case["years"][1]["j_factor"],
              case["years"][2]["j_factor"]))
    print(rule("-"))
    rows = []
    cum = 0.0
    for t, cf in enumerate(flows):
        cum += cf
        rows.append(["Y%d" % t, money(gross[t], 0), money(cf, 0),
                     "%.4f" % (1.0 / ((1.0 + r) ** t)),
                     money(cf / ((1.0 + r) ** t), 0), money(cum, 0)])
    print(table(["year", "gross benefit", "net cash", "discount",
                 "present value", "cumulative"], rows))
    print(rule("-"))
    print("  NPV at %.1f%%          %s" % (r * 100.0, money(npv, 0)))
    print("  ROI over three years  %.1f%%" % (roi * 100.0))
    print("  payback               %s" % (
        "within year 0" if payback == 0 else ("%.2f years" % payback
                                               if payback is not None else "not within 3 years")))
    print("  first-year net cash   %s" % money(flows[1], 0))

    hcar, _, hnpv, hroi, hpay, _ = cash_profile(case, haircut=0.85)
    print(rule("-"))
    print("AUDIT HAIRCUT: 15%% of benefit does not survive review (risk %.0f%%)"
          % case["salvage_risk_pct"])
    print("  NPV %s   ROI %.1f%%   payback %s" % (
        money(hnpv, 0), hroi * 100.0,
        ("%.2f years" % hpay) if hpay is not None else "not within 3 years"))

    print(rule("-"))
    print("SENSITIVITY: NPV (thousands), adoption multiplier x j-factor")
    js = [0.70, 0.85, 1.00]
    ads = [0.60, 0.80, 1.00, 1.20]
    rows = []
    for jm in js:
        vals = [cash_profile(case, adoption_mult=am, j_mult=jm)[2] / 1000.0
                for am in ads]
        rows.append(["j x %.2f" % jm] + ["%.0f" % v for v in vals])
    print(table([""] + ["adopt x %.2f" % am for am in ads], rows,
                aligns=["l"] + ["r"] * len(ads)))
    print(rule("-"))
    print("  HURDLE TEST: payback %.2f years against a 12-month hurdle" % payback
          if payback is not None else "  HURDLE TEST: no payback in three years")
    print("  not met" if (payback is None or payback > 1.0)
          else "  met in the first year")
    print(rule("="))


if __name__ == "__main__":
    main()
