"""Difference-in-differences on a four-period, eight-site panel.

Reads panel.csv. Four sites adopt the assistant between periods 2 and 3.
Prints the site table, the group means, the DiD estimate with a site-level
bootstrap interval, and the pre-trend check.
"""

import random

from common import mean, pct, read_csv, rule, table


def load():
    rows = read_csv("panel.csv")
    for r in rows:
        r["treated"] = int(r["treated"])
        for p in (1, 2, 3, 4):
            r["p%d" % p] = float(r["rate_p%d" % p])
        r["pre"] = (r["p1"] + r["p2"]) / 2.0
        r["post"] = (r["p3"] + r["p4"]) / 2.0
        r["change"] = r["post"] - r["pre"]
    return rows


def did(rows):
    t = [r for r in rows if r["treated"]]
    c = [r for r in rows if not r["treated"]]
    return (mean([r["change"] for r in t])
            - mean([r["change"] for r in c]))


def pre_trend(rows):
    t = [r for r in rows if r["treated"]]
    c = [r for r in rows if not r["treated"]]
    return ((mean([r["p2"] - r["p1"] for r in t])
             - mean([r["p2"] - r["p1"] for r in c])))


def main():
    rows = load()
    t = [r for r in rows if r["treated"]]
    c = [r for r in rows if not r["treated"]]

    print("DIFFERENCE-IN-DIFFERENCES  (panel.csv, 8 sites, 4 periods)")
    print(rule("="))
    print(table(["site", "treated", "p1", "p2", "p3", "p4", "pre", "post",
                 "change"],
                [[r["site"], roff := ("yes" if r["treated"] else "no"),
                  "%.3f" % r["p1"], "%.3f" % r["p2"], "%.3f" % r["p3"],
                  "%.3f" % r["p4"], "%.3f" % r["pre"], "%.3f" % r["post"],
                  "%+.3f" % r["change"]] for r in rows]))
    print(rule("-"))
    tc, cc = mean([r["change"] for r in t]), mean([r["change"] for r in c])
    est = tc - cc
    print("  control change   %+.3f  (n=%d sites)" % (cc, len(c)))
    print("  treated change   %+.3f  (n=%d sites)" % (tc, len(t)))
    print("  DiD estimate     %+.3f  (%+.1f points)" % (est, 100 * est))
    print("  pre-trend gap    %+.3f  (should be near zero)" % pre_trend(rows))
    print(rule("-"))
    rng = random.Random(7)
    draws = []
    for _ in range(10000):
        ts = [rng.choice(t) for _ in t]
        cs = [rng.choice(c) for _ in c]
        draws.append(mean([r["change"] for r in ts])
                     - mean([r["change"] for r in cs]))
    draws.sort()
    print("  bootstrap 95%% interval (site resampling) [%+.3f, %+.3f]" % (
        draws[250], draws[9749]))
    print(rule("-"))
    pre_gap = pre_trend(rows)
    if est > 0 and abs(pre_gap) < est / 3:
        read = "ATTRIBUTABLE: the gap opens after adoption; pre-trends are close."
    elif est > 0:
        read = "CAUTION: positive gap, but pre-trends are not parallel enough."
    else:
        read = "NO EFFECT: the treated sites do not diverge after adoption."
    print("  READ: " + read)
    print("  LIMIT: the site bootstrap treats each site as one observation;")
    print("  it cannot rule out a concurrent change in mix, staffing or demand.")
    print(rule("="))


if __name__ == "__main__":
    main()
