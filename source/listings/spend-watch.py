"""Spend by team and outcome, burn rate and anomaly flags.

Reads spend_log.csv, a 30-day, five-team consumption ledger. Prints spend,
outcomes, cost per outcome, the last-week burn against the month average,
and every team-day above three times that team's median.
"""

import collections
import statistics

from common import money, read_csv, rule, table

BUDGET = 75000.00


def main():
    rows = read_csv("spend_log.csv")
    for r in rows:
        r["spend_usd"] = float(r["spend_usd"])
        r["outcomes"] = int(r["outcomes"])
        r["day"] = int(r["date"][-2:])

    print("SPEND WATCH  (spend_log.csv, 30 days, five teams)")
    print(rule("="))
    total = sum(r["spend_usd"] for r in rows)
    outcomes = sum(r["outcomes"] for r in rows)
    print("  total spend %s   outcomes %d   cost per outcome %s" % (
        money(total), outcomes, money(total / outcomes)))
    print("  monthly budget %s   variance %s (%.1f%%)" % (
        money(BUDGET), money(total - BUDGET),
        100 * (total - BUDGET) / BUDGET))
    print(rule("-"))

    teams = collections.defaultdict(lambda: {"spend": 0.0, "outcomes": 0})
    for r in rows:
        t = teams[r["team"]]
        t["spend"] += r["spend_usd"]
        t["outcomes"] += r["outcomes"]
    out = []
    for name, t in sorted(teams.items(), key=lambda kv: -kv[1]["spend"]):
        out.append([name, money(t["spend"], 0), t["outcomes"],
                    money(t["spend"] / t["outcomes"]),
                    "%.1f%%" % (100 * t["spend"] / total)])
    print(table(["team", "spend", "outcomes", "cost/outcome", "share"], out))
    print(rule("-"))
    last7 = sum(r["spend_usd"] for r in rows if r["day"] > 23)
    prev23 = sum(r["spend_usd"] for r in rows if r["day"] <= 23)
    print("  last 7 days      %s   (daily %s)" % (money(last7), money(last7 / 7.0)))
    print("  first 23 days    %s   (daily %s)" % (money(prev23), money(prev23 / 23.0)))
    print("  run-rate for 30 days from the last week  %s" % money(last7 / 7.0 * 30))
    print(rule("-"))
    flags = []
    by_team = collections.defaultdict(list)
    for r in rows:
        by_team[r["team"]].append(r)
    for name, items in sorted(by_team.items()):
        med = statistics.median(x["spend_usd"] for x in items)
        for x in items:
            if x["spend_usd"] > 3.0 * med:
                flags.append([x["date"], name, money(x["spend_usd"]),
                              money(med), "%.1fx" % (x["spend_usd"] / med)])
    if flags:
        print("  FLAGGED: spend on one team-day above three times its median")
        print(table(["date", "team", "spend", "team median", "ratio"], flags))
    else:
        print("  FLAGGED: none")
    print(rule("-"))
    print("  NOTE: a spike is a question, not a finding. The ledger says who")
    print("  spent; the gateway log says which keys, prompts and outcomes did.")
    print(rule("="))


if __name__ == "__main__":
    main()
