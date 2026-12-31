"""Two-arm holdout analysis: lift, confidence interval, MDE, read.

Reads experiment.csv. The design is a fixed six-week comparison of two
arms with the same case load; the interval is the ordinary difference of
proportions. Prints the ledger and a continue-or-stop read.
"""

import math
import collections

from common import mean, normal_cdf, pct, read_csv, rule, table


def main():
    rows = read_csv("experiment.csv")
    arms = collections.defaultdict(lambda: {"cases": 0, "resolved": 0,
                                           "mins": [], "sd": []})
    for r in rows:
        a = arms[r["arm"]]
        a["cases"] += int(r["cases"])
        a["resolved"] += int(r["resolved"])
        a["mins"].append(float(r["mean_handle_min"]))
        a["sd"].append(float(r["sd_handle_min"]))

    c, t = arms["control"], arms["treatment"]
    pc = c["resolved"] / c["cases"]
    pt = t["resolved"] / t["cases"]
    lift = pt - pc
    se = math.sqrt(pc * (1 - pc) / c["cases"] + pt * (1 - pt) / t["cases"])
    z = lift / se
    pval = 2.0 * (1.0 - normal_cdf(abs(z)))
    lo, hi = lift - 1.96 * se, lift + 1.96 * se
    mde = (1.96 + 0.8416) * se

    print("HOLDOUT READ  (experiment.csv, six weeks, fixed horizon)")
    print(rule("="))
    print(table(["arm", "cases", "resolved", "rate", "mean handle min"],
                [["control", c["cases"], c["resolved"], pct(pc, 2),
                  "%.2f" % mean(c["mins"])],
                 ["treatment", t["cases"], t["resolved"], pct(pt, 2),
                  "%.2f" % mean(t["mins"])]]))
    print(rule("-"))
    print("  lift %+.2f points   SE %.2f pts   z %.2f   two-sided p %.4f" % (
        100 * lift, 100 * se, z, pval))
    print("  95%% interval  [%+.2f, %+.2f] points" % (100 * lo, 100 * hi))
    print("  minimum detectable effect (80%% power) %+.2f points" % (100 * mde))
    print(rule("-"))
    dmin = mean(t["mins"]) - mean(c["mins"])
    se_m = math.sqrt(mean(c["sd"]) ** 2 / c["cases"]
                     + mean(t["sd"]) ** 2 / t["cases"])
    print("  handle time %+.2f min (SE %.2f)  95%% interval [%+.2f, %+.2f]" % (
        dmin, se_m, dmin - 1.96 * se_m, dmin + 1.96 * se_m))
    print(rule("-"))
    if lo > 0 and dmin < 0.75:
        read = "CONTINUE: the lift is positive with a lower bound above zero."
    elif hi < 0:
        read = "STOP: the treatment is worse than control at this sample."
    else:
        read = "HOLD: the interval still includes no effect; extend the test."
    print("  READ: " + read)
    print("  LIMIT: fixed horizon, two arms, same case mix; it cannot price")
    print("  the platform or the change cost, and it says nothing about year 2.")
    print(rule("="))


if __name__ == "__main__":
    main()
