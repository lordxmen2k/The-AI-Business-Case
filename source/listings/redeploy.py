"""Observe, net, convert, book: turning saved time into cash.

Reads redeploy.csv. Saved hours are observed time; verification removes a
share; only the redeployed share is converted at the loaded rate. Time that
is not redeployed is reported as capacity, not cash.
"""

from common import money, pct, read_csv, rule, table

LOADED_RATE = 58.0
VERIFICATION_SHARE = 0.35


def main():
    rows = read_csv("redeploy.csv")
    print("REDEPLOYMENT LEDGER  (redeploy.csv, invoice-query desk)")
    print(rule("="))
    print("Loaded rate %s/h; verification and rework take %.0f%% of observed"
          % (money(LOADED_RATE), 100 * VERIFICATION_SHARE))
    print("saved hours before any value is booked.")
    print(rule("-"))
    out = []
    booked = 0.0
    observed_value = 0.0
    for r in rows:
        q = r["quarter"]
        saved = float(r["saved_hours"])
        share = float(r["redeploy_share"])
        net = saved * (1.0 - VERIFICATION_SHARE)
        converted = net * share
        cash = converted * LOADED_RATE
        observed_value += saved * LOADED_RATE
        booked += cash
        out.append(["Q" + q, "%.0f" % saved, "%.0f" % net, pct(share, 0),
                    "%.0f" % converted, money(cash, 0), money(booked, 0)])
    print(table(["period", "observed h", "net h", "redeployed", "converted h",
                 "booked cash", "cumulative"], out))
    print(rule("-"))
    print("  observed time at the loaded rate   %s" % money(observed_value, 0))
    print("  booked cash after verification     %s" % money(booked, 0))
    print("  conversion of observed value       %.1f%%" % (
        100 * booked / observed_value if observed_value else 0.0))
    print(rule("-"))
    print("  READ: only the converted column is a budget or revenue effect.")
    print("  The gap between observed and booked is the time the organisation")
    print("  did not redeploy; it is capacity, and it is not cash.")
    print(rule("="))


if __name__ == "__main__":
    main()
