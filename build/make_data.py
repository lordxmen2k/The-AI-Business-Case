#!/usr/bin/env python3
"""Generate the worksheet datasets for the code chapter.

The data is synthetic and calibrated to the ranges published in the book's
Part II and Part III: token counts, review minutes and success rates are chosen
to sit inside the reported ranges, not to reproduce any one company.
Deterministic: same seed, same files.

Run:  python3 build/make_data.py
"""
import csv, json, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "code" / "data"
DATA.mkdir(parents=True, exist_ok=True)

rng = random.Random(20261231)

# ---------------------------------------------------------------- prices
prices = {
    "as_of": "2026-12-31",
    "currency": "USD",
    "unit": "per million tokens",
    "models": {
        "frontier-a": {"input": 5.00, "output": 30.00, "cached_input": 0.50},
        "frontier-b": {"input": 3.00, "output": 15.00, "cached_input": 0.30},
        "mid-c":      {"input": 1.00, "output": 5.00,  "cached_input": 0.10},
        "light-d":    {"input": 0.20, "output": 1.25,  "cached_input": 0.02},
    },
    "note": "Illustrative list-price profile captured 2026-12-31; not a quote.",
}
(DATA / "prices.json").write_text(json.dumps(prices, indent=2) + chr(10), encoding="utf-8")

# ---------------------------------------------------------------- baselines
baseline = [
    # workflow, manual minutes per case, loaded hourly rate, manual quality
    ("ticket_triage", 11.0, 62.0, 0.86),
    ("contract_review", 45.0, 95.0, 0.91),
    ("report_draft", 60.0, 88.0, 0.88),
    ("code_review", 25.0, 110.0, 0.93),
    ("invoice_query", 9.0, 55.0, 0.90),
]
with open(DATA / "baseline.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["workflow", "manual_minutes", "loaded_rate_per_hour",
                "manual_success_rate"])
    for row in baseline:
        w.writerow(row)

# ---------------------------------------------------------------- requests
profile = {
    # workflow: (model mix, in tokens, out tokens, review min range, success)
    "ticket_triage": (["mid-c", "light-d"], (22000, 42000), (180, 320), (2.0, 4.5), 0.90),
    "contract_review": (["frontier-b", "frontier-a"], (380000, 620000), (1800, 3200), (6.0, 11.0), 0.86),
    "report_draft": (["frontier-a", "frontier-b"], (260000, 480000), (900, 1500), (9.0, 16.0), 0.84),
    "code_review": (["frontier-a", "frontier-b"], (180000, 360000), (600, 1100), (4.0, 8.0), 0.88),
    "invoice_query": (["light-d", "mid-c"], (6000, 12000), (160, 280), (1.5, 3.0), 0.93),
}
rows = []
for day in range(1, 31):
    for wf, (models, ins, outs, rev, suc) in profile.items():
        n = rng.randint(5, 9) if wf != "report_draft" else rng.randint(2, 5)
        for _ in range(n):
            model = rng.choice(models)
            it = rng.randint(*ins)
            ot = rng.randint(*outs)
            cached = int(it * rng.uniform(0.15, 0.45))
            retries = rng.choices([0, 1, 2], weights=[70, 24, 6])[0]
            lat = rng.randint(900, 5200)
            ok = 1 if rng.random() < suc else 0
            review = round(rng.uniform(*rev) * (1.25 if ok == 0 else 1.0), 1)
            rows.append([day, wf, model, it, ot, cached, retries, lat, ok, review])
with open(DATA / "requests.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["day", "workflow", "model", "in_tokens", "out_tokens",
                "cached_tokens", "retries", "latency_ms", "outcome",
                "review_minutes"])
    w.writerows(rows)

# ---------------------------------------------------------------- holdout
# Two arms over six weeks; per-week cases, resolutions, mean and sd of
# handling minutes. Control is the current process; treatment is the assistant
# with the same staff and a fixed review step.
exp = []
ctl_res, trt_res = 0.742, 0.803
ctl_min, trt_min = 13.4, 12.6
weeks = 6
for week in range(1, weeks + 1):
    cases = 420 + (week % 3) * 18
    c_ok = round(cases * ctl_res + rng.gauss(0, 4))
    t_ok = round(cases * trt_res + rng.gauss(0, 4))
    exp.append([week, "control", cases, c_ok, round(ctl_min + rng.gauss(0, 0.2), 2), 6.1])
    exp.append([week, "treatment", cases, t_ok, round(trt_min + rng.gauss(0, 0.2), 2), 5.8])
with open(DATA / "experiment.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["week", "arm", "cases", "resolved", "mean_handle_min", "sd_handle_min"])
    w.writerows(exp)

# ---------------------------------------------------------------- panel (DiD)
# Eight sites; four adopt the assistant between period 2 and period 3.
# Pre-trend is parallel by construction; treatment adds +0.052 resolution.
panel = []
base_rate = 0.70
for site in range(1, 9):
    treated = 1 if site % 2 == 0 else 0
    base = base_rate + rng.uniform(-0.02, 0.02)
    p1 = base + rng.gauss(0, 0.004)
    p2 = p1 + 0.011 + rng.gauss(0, 0.004)          # common trend
    p3 = p2 + 0.010 + rng.gauss(0, 0.004) + (0.052 if treated else 0.0)
    p4 = p3 + 0.006 + rng.gauss(0, 0.004) + (0.049 if treated else 0.0)
    panel.append([site, treated, round(p1, 4), round(p2, 4), round(p3, 4), round(p4, 4),
                  520 + site * 15])
with open(DATA / "panel.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["site", "treated", "rate_p1", "rate_p2", "rate_p3", "rate_p4", "cases"])
    w.writerows(panel)

# ---------------------------------------------------------------- spend log
teams = ["service", "finance", "engineering", "sales", "legal"]
slog = []
for day in range(1, 31):
    for team in teams:
        base = {"service": 520, "finance": 380, "engineering": 1250,
                "sales": 300, "legal": 260}[team]
        spend = base * rng.uniform(0.85, 1.15)
        outcomes = max(1, int(spend / rng.uniform(1.0, 1.9)))
        slog.append([f"2026-12-{day:02d}", team, "mixed", round(spend, 2), outcomes])
# one cost-exhaustion-like spike
slog[12 * len(teams) + 2][3] = 4300.0
with open(DATA / "spend_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["date", "team", "model", "spend_usd", "outcomes"])
    w.writerows(slog)

# ---------------------------------------------------------------- redeployment
# Saved hours observed at the invoice-query desk, and how much of the net
# time was actually redeployed or removed from the budget each quarter.
redeploy = [
    (1, 1620, 0.12),
    (2, 1880, 0.20),
    (3, 2140, 0.31),
    (4, 2290, 0.40),
]
with open(DATA / "redeploy.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["quarter", "saved_hours", "redeploy_share"])
    for q, hours, share in redeploy:
        w.writerow([q, hours, share])

# ---------------------------------------------------------------- case inputs
case = {
    "name": "Service desk assistant, three-year case",
    "discount_rate": 0.10,
    "build_cost": 165000,
    "change_cost": 55000,
    "annual_subscription": 48000,
    "years": [{"year": 1, "volume": 52000, "adoption": 0.35, "j_factor": 0.78},
              {"year": 2, "volume": 60000, "adoption": 0.68, "j_factor": 0.95},
              {"year": 3, "volume": 64000, "adoption": 0.80, "j_factor": 1.00}],
    "baseline_cost_per_case": 9.17,
    "ai_cost_per_case": 2.14,   # invoice_query, mid-c, requests.csv
    "salvage_risk_pct": 15,
}
(DATA / "case_inputs.json").write_text(json.dumps(case, indent=2) + chr(10), encoding="utf-8")

print("wrote", len(rows), "requests,", len(exp), "experiment rows,", len(panel),
      "panel rows,", len(slog), "spend rows")
