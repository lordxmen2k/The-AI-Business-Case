"""Full cost per successful outcome, by workflow and model tier.

Reads the request log, the price table and the manual baseline. Prints the
ledger rather than a verdict: token cost, review cost, retry cost, total
cost per case, cost per successful outcome, and the manual comparison.
"""

import collections

from common import load_json, pct, read_csv, rule, money, table


def main():
    prices = load_json("prices.json")["models"]
    baseline = {r["workflow"]: r for r in read_csv("baseline.csv")}
    rows = read_csv("requests.csv")

    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r["workflow"], r["model"])].append(r)

    print("UNIT COST LEDGER  (requests.csv, prices.json, baseline.csv)")
    print(rule("="))
    print("Assumption: cached_tokens are part of in_tokens and billed at the")
    print("cached rate; retries re-bill the whole request at the same profile.")
    print(rule("-"))

    summary = []
    for (wf, model), items in sorted(groups.items()):
        rate = float(baseline[wf]["loaded_rate_per_hour"])
        n = len(items)
        token_cost = 0.0
        review_cost = 0.0
        for r in items:
            p = prices[model]
            tin = int(r["in_tokens"])
            tcached = int(r["cached_tokens"])
            tout = int(r["out_tokens"])
            attempts = 1 + int(r["retries"])
            one = ((tin - tcached) * p["input"] + tcached * p["cached_input"]
                   + tout * p["output"]) / 1000000.0
            token_cost += one * attempts
            review_cost += float(r["review_minutes"]) / 60.0 * rate
        total = token_cost + review_cost
        ok = sum(int(r["outcome"]) for r in items)
        cost_per_case = total / n
        cost_per_ok = total / ok if ok else float("nan")
        success = ok / n
        manual = baseline[wf]
        manual_case = float(manual["manual_minutes"]) / 60.0 * rate
        manual_ok = manual_case / float(manual["manual_success_rate"])
        summary.append((wf, model, n, success, cost_per_case, cost_per_ok,
                        manual_case, manual_ok, manual_ok - cost_per_ok))

    hdr = ["workflow", "model", "n", "success", "cost/case",
           "cost/ok", "manual/case", "manual/ok", "saving/ok"]
    body = [[wf, model, "%d" % n, pct(s), money(cc), money(co),
             money(mc), money(mo), money(sv)]
            for wf, model, n, s, cc, co, mc, mo, sv in summary]
    print(table(hdr, body))

    print(rule("-"))
    print("DEAREST AND CHEAPEST MODEL TIER IN EACH WORKFLOW")
    by_wf = collections.defaultdict(list)
    for row in summary:
        by_wf[row[0]].append(row)
    for wf, items in sorted(by_wf.items()):
        items.sort(key=lambda x: x[5])
        lo = items[0]
        hi = items[-1]
        print("  %-15s cheapest %-10s %s/ok   dearest %-10s %s/ok" % (
            wf, lo[1], money(lo[5]), hi[1], money(hi[5])))

    ok_all = sum(int(r["outcome"]) for r in rows)
    total_all = sum(r[2] * r[4] for r in summary)
    review_all = sum(float(r["review_minutes"]) / 60.0
                     * float(baseline[r["workflow"]]["loaded_rate_per_hour"])
                     for r in rows)
    print(rule("-"))
    print("BLENDED, ALL WORKFLOWS")
    print("  requests %d   successful %d (%.3f)   total cost %s" % (
        len(rows), ok_all, ok_all / len(rows), money(total_all)))
    print("  cost per successful outcome  %s" % money(total_all / ok_all))
    print("  human review share of run cost %.1f%%" % (100.0 * review_all / total_all))
    print("  token share of run cost %.1f%%" % (100.0 * (total_all - review_all) / total_all))
    print(rule("="))


if __name__ == "__main__":
    main()
