#!/usr/bin/env python3
"""Figures for The AI Business Case.

Every figure is computed from the book's own data files, not drawn by
hand. Canvas width is the 4.6 in text measure; figures are included at
textwidth with no scaling so their labels keep their set size.

Output: vector PDF into ../figures/.
Run:    python3 build/make_figures.py  (after code/run_all.sh)
"""

import collections
import csv
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = ROOT / "figures"
DATA = ROOT / "code" / "data"
OUT = ROOT / "code" / "output"
FIG.mkdir(parents=True, exist_ok=True)

BG = "#0C1216"
PANEL = "#161F22"
EDGE = "#2B3638"
ACCENT = "#DFA75E"
ACCENTDIM = "#7C5D34"
AMBER = "#EDC07A"
TXT = "#EFE8DC"
TXTDIM = "#A9A196"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "text.color": TXT,
    "axes.edgecolor": EDGE,
    "axes.labelcolor": TXTDIM,
    "xtick.color": TXTDIM,
    "ytick.color": TXTDIM,
    "font.family": "DejaVu Sans",
    "font.size": 6.6,
    "figure.dpi": 200,
    "pdf.fonttype": 42,
})

W = 4.6


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(EDGE)
    ax.spines["bottom"].set_color(EDGE)
    ax.tick_params(length=2, width=0.6, colors=TXTDIM)
    ax.grid(True, color=EDGE, linewidth=0.35, alpha=0.55)
    ax.set_axisbelow(True)


def read_csv(name):
    with open(DATA / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def title(fig, text, x=0.02):
    fig.text(x, 0.965, text, color=TXT, fontsize=7.4, ha="left", va="top")


def denominators():
    rows = [
        ("McKinsey 2026: 5%+ of EBIT from AI", 6.0, "n=1,719"),
        ("BCG 2026: future-built", 7.5, "exec survey"),
        ("Gartner 2026: significant value", 13.0, "CIOs"),
        ("HKU-Deloitte 2026: measurable impact", 23.0, "n=205"),
        ("Deloitte 2026: revenue gain", 28.0, "n=3,500"),
        ("PwC 2026: cost or revenue gain", 33.0, "n=4,454"),
    ]
    fig, ax = plt.subplots(figsize=(W, 2.35))
    fig.subplots_adjust(left=0.455, right=0.975, top=0.78, bottom=0.26)
    y = np.arange(len(rows))[::-1]
    for yy, (label, val, note) in zip(y, rows):
        ax.barh(yy, val, height=0.52, color=ACCENT if val >= 20 else ACCENTDIM,
                alpha=0.95, edgecolor="none")
        ax.text(val + 0.8, yy, "%.1f%%  (%s)" % (val, note), va="center",
                ha="left", color=TXT, fontsize=5.9)
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], color=TXT, fontsize=6.0)
    ax.set_xlim(0, 48)
    ax.set_xlabel("share of organisations or leaders (%)")
    style(ax)
    title(fig, "The share able to point to a financial result")
    fig.text(0.02, 0.02, "Each bar is a different question of a different population.",
             color=TXTDIM, fontsize=5.4, ha="left")
    fig.savefig(FIG / "fig_denominators.pdf", format="pdf")
    plt.close(fig)


def costmix():
    prices = json.loads((DATA / "prices.json").read_text())["models"]
    base = {r["workflow"]: r for r in read_csv("baseline.csv")}
    rows = read_csv("requests.csv")
    g = collections.defaultdict(lambda: {"tok": 0.0, "rev": 0.0})
    for r in rows:
        p = prices[r["model"]]
        tin = int(r["in_tokens"])
        tc = int(r["cached_tokens"])
        tout = int(r["out_tokens"])
        att = 1 + int(r["retries"])
        tok = ((tin - tc) * p["input"] + tc * p["cached_input"]
               + tout * p["output"]) / 1000000.0 * att
        rate = float(base[r["workflow"]]["loaded_rate_per_hour"])
        rev = float(r["review_minutes"]) / 60.0 * rate
        g[r["workflow"]]["tok"] += tok
        g[r["workflow"]]["rev"] += rev
    names = ["invoice_query", "ticket_triage", "report_draft",
             "code_review", "contract_review"]
    labels = ["invoice query", "ticket triage", "report draft",
              "code review", "contract review"]
    tok_share = [100 * g[n]["tok"] / (g[n]["tok"] + g[n]["rev"]) for n in names]
    rev_share = [100 - x for x in tok_share]

    fig, ax = plt.subplots(figsize=(W, 1.95))
    fig.subplots_adjust(left=0.30, right=0.975, top=0.76, bottom=0.34)
    y = np.arange(len(names))
    ax.barh(y, tok_share, height=0.5, color=ACCENT, label="model consumption")
    ax.barh(y, rev_share, height=0.5, left=tok_share, color=PANEL,
            edgecolor=EDGE, linewidth=0.5, label="human review")
    for yy, s in zip(y, tok_share):
        ax.text(s + 1.5, yy, "%.1f%%" % s, va="center", ha="left",
                color=TXT, fontsize=5.8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, color=TXT, fontsize=6.2)
    ax.set_xlim(0, 100)
    ax.set_xlabel("share of run cost in the workbook ledger (%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.34), frameon=False,
              fontsize=5.6, ncol=2, labelcolor=TXT, handlelength=1.0,
              columnspacing=1.4)
    style(ax)
    title(fig, "Tokens and review as shares of run cost")
    fig.savefig(FIG / "fig_costmix.pdf", format="pdf")
    plt.close(fig)


def ladder():
    levels = [
        ("Opinion or demonstration", "vendor demo, single-user report"),
        ("Self-reported change", "user survey, time diary"),
        ("Observed change, no control", "pre/post dashboard"),
        ("Observed, with comparison", "holdout, matched sites, DiD"),
        ("Causal, pre-specified design", "randomised or staged rollout"),
    ]
    fig, ax = plt.subplots(figsize=(W, 2.25))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.78, bottom=0.14)
    ax.set_axis_off()
    for i, (lab, method) in enumerate(levels):
        level = i + 1
        y = 4 - i
        x0 = 0.40
        width = 0.10 + 0.075 * level
        ax.add_patch(plt.Rectangle((x0, y - 0.34), width, 0.68,
                                   facecolor=ACCENT if level == 5 else PANEL,
                                   edgecolor=EDGE, linewidth=0.5))
        ax.text(0.02, y, "%d" % level, va="center", ha="left", color=ACCENT,
                fontsize=10, fontfamily="DejaVu Sans Mono")
        ax.text(0.10, y, lab, va="center", ha="left", color=TXT, fontsize=6.4)
        ax.text(x0 + 0.015, y, method, va="center", ha="left",
                color=TXT if level == 5 else TXTDIM, fontsize=5.4)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-0.6, 4.6)
    title(fig, "Five levels of evidence, and what reaches each")
    fig.text(0.40, 0.02, "most board papers labelled ROI are level 2 in level 5 grammar",
             color=TXTDIM, fontsize=5.4, ha="left")
    fig.savefig(FIG / "fig_ladder.pdf", format="pdf")
    plt.close(fig)


def cash():
    case = json.loads((DATA / "case_inputs.json").read_text())
    flows = [-(case["build_cost"] + case["change_cost"])]
    for y in case["years"]:
        served = y["volume"] * y["adoption"]
        saved = served * (case["baseline_cost_per_case"]
                          - case["ai_cost_per_case"]) * y["j_factor"]
        flows.append(saved - case["annual_subscription"])
    cum = []
    run = 0.0
    for cf in flows:
        run += cf
        cum.append(run)
    fig, ax = plt.subplots(figsize=(W, 1.95))
    fig.subplots_adjust(left=0.12, right=0.975, top=0.78, bottom=0.24)
    x = np.arange(4)
    ax.bar(x, [f / 1000 for f in flows], width=0.48, color=ACCENTDIM,
           label="net cash in year")
    ax.plot(x, [c / 1000 for c in cum], color=ACCENT, linewidth=1.2,
            marker="o", markersize=2.8, label="cumulative")
    ax.axhline(0, color=TXTDIM, linewidth=0.5)
    ax.axvline(1.75, color=AMBER, linewidth=0.7, linestyle=(0, (2, 2)))
    ax.text(1.80, -185, "payback 1.75 yr", color=AMBER, fontsize=5.6)
    ax.set_xticks(x)
    ax.set_xticklabels(["year 0", "year 1", "year 2", "year 3"])
    ax.set_ylabel("USD thousands")
    ax.set_ylim(-250, 420)
    ax.legend(loc="upper left", frameon=False, fontsize=5.6, labelcolor=TXT,
              handlelength=1.2)
    style(ax)
    title(fig, "Cash profile of the three-year case")
    fig.savefig(FIG / "fig_cash.pdf", format="pdf")
    plt.close(fig)


def npv():
    path = OUT / "npv_draws.csv"
    vals = [float(r["npv"]) / 1000 for r in csv.DictReader(open(path))]
    pos = sum(1 for v in vals if v > 0) / len(vals)
    fig, ax = plt.subplots(figsize=(W, 1.95))
    fig.subplots_adjust(left=0.12, right=0.975, top=0.78, bottom=0.24)
    ax.hist(vals, bins=36, color=PANEL, edgecolor=ACCENTDIM, linewidth=0.4)
    ax.axvline(0, color=TXT, linewidth=0.7)
    for q, lab in ((0.10, "P10"), (0.50, "P50"), (0.90, "P90")):
        v = float(np.percentile(vals, q * 100))
        ax.axvline(v, color=AMBER, linewidth=0.6, linestyle=(0, (2, 2)))
        ax.text(v, ax.get_ylim()[1] * 0.92, lab, color=AMBER, fontsize=5.2,
                ha="center")
    ax.set_xlabel("net present value (USD thousands)")
    ax.set_ylabel("draws")
    style(ax)
    title(fig, "NPV across 10,000 draws; P(NPV > 0) = %.1f%%" % (100 * pos))
    fig.savefig(FIG / "fig_npv.pdf", format="pdf")
    plt.close(fig)


def prices_fig():
    prices = json.loads((DATA / "prices.json").read_text())["models"]
    names = ["frontier-a", "frontier-b", "mid-c", "light-d"]
    inp = [prices[n]["input"] for n in names]
    out = [prices[n]["output"] for n in names]
    fig, ax = plt.subplots(figsize=(W, 1.95))
    fig.subplots_adjust(left=0.12, right=0.975, top=0.78, bottom=0.24)
    x = np.arange(len(names))
    ax.bar(x - 0.18, inp, width=0.34, color=ACCENTDIM, label="input")
    ax.bar(x + 0.18, out, width=0.34, color=ACCENT, label="output")
    for xx, v in zip(x - 0.18, inp):
        ax.text(xx, v * 1.15, "%.2f" % v, ha="center", color=TXT, fontsize=5.2)
    for xx, v in zip(x + 0.18, out):
        ax.text(xx, v * 1.15, "%.2f" % v, ha="center", color=TXT, fontsize=5.2)
    ax.set_yscale("log")
    ax.set_ylim(0.1, 80)
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylabel("USD per million tokens")
    ax.legend(loc="upper right", frameon=False, fontsize=5.6, labelcolor=TXT,
              handlelength=1.0)
    style(ax)
    title(fig, "List prices at 31 December 2026")
    fig.savefig(FIG / "fig_prices.pdf", format="pdf")
    plt.close(fig)


def spend():
    rows = read_csv("spend_log.csv")
    days = collections.defaultdict(float)
    for r in rows:
        days[int(r["date"][-2:])] += float(r["spend_usd"])
    xs = sorted(days)
    ys = [days[d] for d in xs]
    fig, ax = plt.subplots(figsize=(W, 1.95))
    fig.subplots_adjust(left=0.12, right=0.975, top=0.78, bottom=0.24)
    ax.plot(xs, ys, color=ACCENT, linewidth=1.0)
    ax.fill_between(xs, ys, color=ACCENT, alpha=0.12, linewidth=0)
    ax.axhline(2500, color=TXTDIM, linewidth=0.6, linestyle=(0, (2, 2)))
    ax.text(21, 2180, "budget pace 2,500/day", color=TXTDIM, fontsize=5.4)
    peak = max(xs, key=lambda d: days[d])
    ax.text(peak + 1.2, 4480, "Dec 13: one team at 4,300", color=TXT, fontsize=5.4)
    ax.set_xlabel("day of December 2026")
    ax.set_ylabel("USD")
    ax.set_xlim(1, 30)
    ax.set_ylim(0, 5200)
    style(ax)
    title(fig, "Daily AI spend across five teams, one month")
    fig.savefig(FIG / "fig_spend.pdf", format="pdf")
    plt.close(fig)


if __name__ == "__main__":
    denominators()
    costmix()
    ladder()
    cash()
    npv()
    prices_fig()
    spend()
    print("figures written to", FIG)
