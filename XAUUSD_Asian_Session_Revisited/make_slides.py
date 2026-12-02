"""Build the LinkedIn carousel (1080x1350 portrait slides + one PDF) from aggregate results and a simulation.

Colour rule used on every slide: gold = real gold-futures results, grey = coin flip / random walk.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle

from baseline import session_stats

HERE = Path(__file__).resolve().parent
OUT = HERE / "slides"
S = json.loads((HERE / "results_summary.json").read_text())

BG, INK, INK2, RULE = "#F7F4EE", "#16181C", "#5D636E", "#E3DDD1"
GOLD, GOLD_DK, GOLD_LT, GREY = "#B8862B", "#8A6316", "#E2C98F", "#A2A6AD"
FONT = "Avenir Next"
TOTAL = 9
HANDLE = "@galileoChr  ·  Gold futures research"
DATA = "Data: CME gold futures (GC), 1-minute bars, 2010–2026, via Databento. Aggregate results only."

plt.rcParams.update({"font.family": FONT, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.edgecolor": RULE, "font.size": 15})


def slide(n: int, kicker: str, headline: str, sub: str | None = None, note: str | None = None):
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(BG)
    fig.text(0.075, 0.935, kicker.upper(), fontsize=15, weight="bold", color=GOLD, fontfamily=FONT)
    fig.text(0.075, 0.915, headline, fontsize=40, weight="bold", va="top", linespacing=1.12)
    if sub:
        lines = headline.count("\n") + 1
        fig.text(0.075, 0.905 - 0.052 * lines, sub, fontsize=19, color=INK2, va="top", linespacing=1.35)
    fig.add_artist(plt.Line2D([0.075, 0.925], [0.06, 0.06], color=RULE, lw=1.2))
    fig.text(0.075, 0.035, HANDLE, fontsize=13, color=INK2)
    fig.text(0.925, 0.035, f"{n} / {TOTAL}", fontsize=13, color=INK2, ha="right")
    if note:
        fig.text(0.075, 0.075, note, fontsize=11.5, color=INK2, va="bottom", linespacing=1.4)
    return fig


def style(ax, grid_y=True):
    ax.set_facecolor(BG)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0, labelsize=14)
    if grid_y:
        ax.yaxis.grid(True, color=RULE, lw=1)
        ax.set_axisbelow(True)


def pct(x, d=1):
    return f"{100 * x:.{d}f}%"


# ------------------------------------------------------------------ random-walk baseline (simulated, no data)
KS = np.r_[np.linspace(0.6, 4.0, 18)]
curve = [session_stats(k=k, days=6000, seed=1) for k in KS]
rate_2024, days_2024 = 1702 / 1005, 900 / 1005
k_lo, k_hi = 0.5, 4.0
for _ in range(30):                               # match the 2024 count of reversals per day
    k = (k_lo + k_hi) / 2
    _, _, per_day = session_stats(k=k, days=6000, seed=1)
    k_lo, k_hi = (k, k_hi) if per_day > rate_2024 else (k_lo, k)
rw_days, rw_retr, rw_rate = session_stats(k=k, days=20000, seed=2)


def s1():
    fig = slide(1, "Trading research · Gold futures", "I re-tested my own\ntrading research.\nProperly, this time.",
                "16 years of 1-minute COMEX gold data.\nRules written down before looking at a single result.")
    ax = fig.add_axes([0.0, 0.22, 1.0, 0.38])
    rng = np.random.default_rng(7)
    for i, a in enumerate((0.25, 0.45, 1.0)):
        y = np.cumsum(rng.normal(0, 1, 400))
        ax.plot(y - y.mean() + (i - 1) * 6, color=GREY if i < 2 else GOLD, lw=2.2 if i == 2 else 1.4, alpha=a)
    ax.axis("off")
    ax.set_facecolor(BG)
    fig.text(0.925, 0.215, "illustration: simulated prices", fontsize=11, color=INK2, ha="right")
    for x, big, small in ((0.075, "4,210", "Asian sessions"), (0.39, "16 yrs", "2010 – 2026"), (0.66, "4", "questions tested")):
        fig.text(x, 0.135, big, fontsize=40, weight="bold", color=GOLD_DK)
        fig.text(x, 0.105, small, fontsize=16, color=INK2)
    return fig


def s2():
    fig = slide(2, "The 2024 finding", "In 2024 I counted reversals\nin the Asian session.")
    fig.text(0.075, 0.70, pct(days_2024), fontsize=120, weight="bold", color=GOLD)
    fig.text(0.08, 0.655, "of days had at least one reversal\n(my XAUUSD data, 2021–2024, 1,005 days)",
             fontsize=20, color=INK, va="top", linespacing=1.35)
    fig.text(0.075, 0.535, "I read that as an edge. Then I asked a better question:", fontsize=20, color=INK2)
    fig.text(0.075, 0.49, "What does a coin-flip price do?", fontsize=28, weight="bold")
    fig.text(0.075, 0.28, f"{100 * rw_days:.0f}%", fontsize=120, weight="bold", color=GREY)
    fig.text(0.08, 0.235, "of days on a random walk with the same\nnumber of swings per day (simulated)",
             fontsize=20, color=INK, va="top", linespacing=1.35)
    fig.text(0.075, 0.12, "Reversals on most days are what randomness looks like.", fontsize=21, weight="bold")
    return fig


def s3():
    fig = slide(3, "The baseline", "My 2024 number sits right\non the random-walk line.",
                "Each grey point: a random walk measured with a different\nswing size. Gold: my real 2024 result.")
    ax = fig.add_axes([0.13, 0.2, 0.8, 0.5])
    style(ax)
    x = [c[2] for c in curve]
    y = [100 * c[0] for c in curve]
    ax.plot(x, y, color=GREY, lw=3, marker="o", ms=7, mfc=BG, mew=2.5)
    ax.scatter([rate_2024], [100 * days_2024], s=420, color=GOLD, zorder=5, edgecolor=BG, lw=3)
    ax.annotate("My 2024 data\n89.6% of days", (rate_2024, 100 * days_2024), xytext=(rate_2024 + 0.35, 72),
                fontsize=17, weight="bold", color=GOLD_DK, arrowprops=dict(arrowstyle="-", color=GOLD, lw=1.5))
    ax.text(0.95, 52, "coin-flip price\n(random walk)", fontsize=15, color=INK2, va="top", weight="bold")
    ax.set_xlabel("reversals per day", fontsize=16, labelpad=12)
    ax.set_ylabel("days with at least one reversal (%)", fontsize=16, labelpad=12)
    ax.set_ylim(25, 102)
    ax.set_xlim(0, max(x) + 0.35)
    fig.text(0.075, 0.08, "Simulation: 6,000 days of hourly random-walk prices, zigzag reversal detection, "
             "a 9-hour session window.\nThe original indicator's settings are unknown, so the swing size is "
             "matched on reversals per day (1.69).", fontsize=11.5, color=INK2, va="bottom", linespacing=1.4)
    return fig


def s4():
    r = S["rq001"]
    fig = slide(4, "Question 1 · Breakouts", "After a breakout, back to\nthe middle, or keep going?")
    ax = fig.add_axes([0.075, 0.52, 0.85, 0.27])
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.add_patch(Rectangle((0.2, 1.0), 4.0, 1.6, fc=GOLD_LT, ec="none", alpha=0.55))
    ax.text(2.2, 2.2, "Asian range", ha="center", va="center", fontsize=17, color=GOLD_DK, weight="bold")
    ax.text(2.2, 1.55, "middle", ha="center", va="center", fontsize=13, color=GOLD_DK)
    ax.plot([0.2, 4.2], [1.8, 1.8], color=GOLD_DK, ls=(0, (4, 4)), lw=1.4)
    ax.plot([4.2, 5.4], [2.4, 2.75], color=INK, lw=3)
    ax.scatter([5.4], [2.75], s=110, color=INK, zorder=4)
    ax.text(5.5, 2.95, "breakout", fontsize=15, color=INK)
    ax.annotate("", (8.4, 3.7), (5.6, 2.8), arrowprops=dict(arrowstyle="-|>", color=GOLD, lw=3, mutation_scale=22))
    ax.annotate("", (8.4, 1.8), (5.6, 2.7), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=3, mutation_scale=22))
    ax.text(8.55, 3.7, "keeps going\n(same distance)", fontsize=15, va="center", color=GOLD_DK, weight="bold")
    ax.text(8.55, 1.8, "back to the\nmiddle", fontsize=15, va="center", color=INK2, weight="bold")
    ax.text(0.2, 0.35, "Which level is touched first? A coin flip says 50 / 50.", fontsize=16, color=INK2)

    ax = fig.add_axes([0.075, 0.2, 0.85, 0.27])
    style(ax, grid_y=False)
    rows = [("2010–2021\nall Asian breakouts", r["development_2010_2021"]),
            ("2022–2026, untouched years\nall Asian breakouts", r["confirmation_2022_2026"]),
            ("2022–2026, untouched years\nearly-Asia breakouts", r["early_asia_4h_confirmation"])]
    for i, (lab, d) in enumerate(rows):
        y = len(rows) - 1 - i
        cont = 1 - d["midpoint_first"]
        lo, hi = 1 - d["interval"][1], 1 - d["interval"][0]
        ax.plot([lo * 100, hi * 100], [y, y], color=GOLD_LT, lw=12, solid_capstyle="round")
        ax.scatter([cont * 100], [y], s=260, color=GOLD, zorder=4, edgecolor=BG, lw=2.5)
        ax.text(hi * 100 + 0.8, y, f"{100 * cont:.1f}%", va="center", fontsize=19, weight="bold", color=GOLD_DK)
        ax.text(38.6, y, lab, va="center", ha="left", fontsize=13.5, color=INK, linespacing=1.25)
    ax.axvline(50, color=GREY, lw=2, ls=(0, (5, 4)))
    ax.text(50, len(rows) - 0.35, "coin flip 50%", ha="center", fontsize=14, color=INK2)
    ax.set_xlim(38.5, 64)
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.set_yticks([])
    ax.set_xticks([50, 55, 60])
    ax.set_xticklabels(["50%", "55%", "60%"])
    ax.set_xlabel("share of breakouts that kept going (bar = 95% interval)", fontsize=14, labelpad=10)
    ax.xaxis.set_label_coords(0.62, -0.16)
    fig.text(0.075, 0.08, "Breakouts kept going slightly more often than a coin flip. Small, but it held in "
             "years I never looked at\nwhile designing the test. " + DATA, fontsize=11.5, color=INK2, va="bottom",
             linespacing=1.4)
    return fig


def s5():
    d = S["rq002_confirmation"]
    fig = slide(5, "Question 2 · Fibonacci", "Pullbacks don't stop at\nFibonacci levels.",
                f"They stop where a random walk stops.\n{d['breakouts']:,} breakouts, 2022–2026 (untouched years).")
    ax = fig.add_axes([0.13, 0.2, 0.8, 0.5])
    style(ax)
    lv = np.array([x["level"] for x in d["depth"]]) * 100
    g = np.array([x["gold"] for x in d["depth"]]) * 100
    rw = np.array([x["random_walk"] for x in d["depth"]]) * 100
    for f in (23.6, 38.2, 50, 61.8, 78.6):
        ax.axvline(f, color=GOLD_LT, lw=1.3, zorder=0)
        ax.text(f, 101, f"{f:g}", ha="center", fontsize=12.5, color=GOLD_DK)
    ax.plot(lv, rw, color=GREY, lw=4, ls=(0, (5, 3)))
    ax.plot(lv, g, color=GOLD, lw=4, marker="o", ms=9, mfc=GOLD, mec=BG, mew=2)
    ax.text(100, rw[-1] + 9, "random walk", color=INK2, fontsize=17, weight="bold", ha="right")
    ax.text(100, g[-1] - 9, "gold", color=GOLD_DK, fontsize=17, weight="bold", ha="right")
    ax.set_xlabel("pullback depth, % of the Asian range (0 = broken edge, 100 = far edge)", fontsize=15, labelpad=12)
    ax.set_ylabel("breakouts reaching that depth (%)", fontsize=16, labelpad=12)
    ax.set_ylim(0, 106)
    ax.set_xlim(-3, 103)
    fc = d["fibonacci_clustering"]
    fig.text(0.075, 0.08, f"Fibonacci levels (gold ticks) got no more pullback turns than other levels: clustering "
             f"ratio {fc['ratio']:.2f}, random-data\nrange {fc['null_95'][0]:.2f}–{fc['null_95'][1]:.2f}, p = "
             f"{fc['p']:.2f}. " + DATA, fontsize=11.5, color=INK2, va="bottom", linespacing=1.4)
    return fig


def s6():
    d = S["rq003_development"]
    sel = d["selected"]
    fig = slide(6, "Question 3 · A grid bot", "A 96.5% win rate\nthat still loses money.",
                "72 versions of a mean-reversion grid bot, with realistic\ncosts. 0 of 72 made money.")
    ax = fig.add_axes([0.13, 0.2, 0.8, 0.48])
    style(ax)
    w = np.array([c["win_rate"] for c in d["configs"]]) * 100
    n = np.array([c["needed"] for c in d["configs"]]) * 100
    lo = min(w.min(), n.min()) - 1.5
    ax.fill_between([lo, 100], [lo, 100], [100, 100], color=GOLD_LT, alpha=0.35, lw=0)
    ax.plot([lo, 100], [lo, 100], color=INK2, lw=1.5, ls=(0, (5, 4)))
    ax.text(lo + 1, 99.3, "profitable zone: wins more often than needed", fontsize=14, color=GOLD_DK, va="top")
    ax.scatter(n, w, s=90, color=GOLD, edgecolor=BG, lw=1.5, zorder=4)
    sx, sy = 100 * sel["breakeven_win_rate"], 100 * sel["win_rate"]
    ax.scatter([sx], [sy], s=380, facecolor="none", edgecolor=INK, lw=2.5, zorder=5)
    ax.annotate(f"best version\nwon {pct(sel['win_rate'])}, needed {pct(sel['breakeven_win_rate'])}",
                (sx, sy), xytext=(sx - 30, sy - 14), fontsize=16, weight="bold",
                arrowprops=dict(arrowstyle="-", color=INK, lw=1.3))
    ax.set_xlabel("win rate needed to break even (%)", fontsize=16, labelpad=12)
    ax.set_ylabel("win rate achieved (%)", fontsize=16, labelpad=12)
    ax.set_xlim(lo, 100)
    ax.set_ylim(lo, 100)
    fig.text(0.075, 0.08, "Many small wins, a few large losses: one stopped-out basket erased dozens of wins.\n"
             "Tested on 2010–2021 with conservative fills and $1/contract commission; the 2022–2026 check is still "
             "pending.\n" + DATA, fontsize=11.5, color=INK2, va="bottom", linespacing=1.4)
    return fig


def s7():
    d = S["rq004_development"]["vr_60min_by_sampling"]
    fig = slide(7, "Question 4 · Choppiness", "“Asia is choppy” was mostly\nbid-ask bounce.",
                "Sampled every minute, gold looks like it keeps reversing.\nSampled every 15 minutes, it moves like "
                "a random walk.")
    ax = fig.add_axes([0.13, 0.2, 0.72, 0.48])
    style(ax)
    xs = [1, 5, 15]
    shades = {"asia": GOLD, "london": GOLD_DK, "new_york": "#D9B25E"}
    names = {"asia": "Asia", "london": "London", "new_york": "New York"}
    for s, c in shades.items():
        ys = [d[s][str(x)] for x in xs]
        ax.plot(range(3), ys, color=c, lw=4, marker="o", ms=11, mec=BG, mew=2)
        ax.text(0 - 0.08, ys[0], names[s], color=c, fontsize=16, weight="bold", va="center", ha="right")
    ax.axhline(1.0, color=GREY, lw=2.5, ls=(0, (5, 4)))
    ax.text(2.15, 1.004, "random walk = 1.0", fontsize=15, color=INK2, va="bottom", ha="right")
    ax.set_xticks(range(3))
    ax.set_xticklabels(["every minute", "every 5 min", "every 15 min"], fontsize=15)
    ax.set_xlim(-0.55, 2.15)
    ax.set_ylim(0.865, 1.02)
    ax.set_yticks([0.88, 0.90, 0.92, 0.94, 0.96, 0.98, 1.00])
    ax.set_ylabel("choppiness score for 1-hour moves\n(below 1 = moves undo themselves)", fontsize=15, labelpad=12)
    fig.text(0.075, 0.08, "Trades alternate between the bid and the ask, which fakes small reversals at 1-minute "
             "scale.\nA trader pays that spread; nobody earns it. Variance ratio, 2010–2021; final check pending.\n"
             + DATA, fontsize=11.5, color=INK2, va="bottom", linespacing=1.4)
    return fig


def s8():
    fig = slide(8, "What I'd tell my 2024 self", "Four rules I now\nuse for every idea.")
    rules = [("Compare with a coin flip.", "A number means nothing until you know what randomness would give."),
             ("Write the rules first.", "Definitions, windows and thresholds are frozen before any result is seen."),
             ("Keep years untouched.", "Design on 2010–2021, then test once on 2022–2026. No second chances."),
             ("Count the costs.", "A 96% win rate can still lose. Spreads and fees decide.")]
    for i, (h, t) in enumerate(rules):
        y = 0.72 - i * 0.125
        fig.text(0.075, y, f"{i + 1}", fontsize=54, weight="bold", color=GOLD, va="center")
        fig.text(0.17, y + 0.018, h, fontsize=25, weight="bold", va="center")
        fig.text(0.17, y - 0.025, t, fontsize=16.5, color=INK2, va="center")
    box = FancyBboxPatch((0.075, 0.115), 0.85, 0.125, boxstyle="round,pad=0.0,rounding_size=0.02",
                         transform=fig.transFigure, fc="#EFE6D3", ec="none")
    fig.add_artist(box)
    h4 = S["rq001"]["early_asia_4h_confirmation"]
    fig.text(0.1, 0.205, "What survived", fontsize=15, weight="bold", color=GOLD_DK)
    fig.text(0.1, 0.175, f"Early-Asia breakouts kept going {pct(1 - h4['midpoint_first'], 0)} of the time in the "
             f"untouched\nyears ({h4['resolved']} events). Next test: does it survive trading costs?",
             fontsize=17, va="top", linespacing=1.35)
    return fig


def s9():
    fig = slide(9, "Read the full study", "Everything is open.")
    items = [("Write-up and charts", "github.com/galileoChr/Projects_galileo"),
             ("A notebook you can run", "the random-walk test from slide 3, no data needed"),
             ("The 2024 notebook", "kept as it was, with a note on what changed")]
    for i, (h, t) in enumerate(items):
        y = 0.7 - i * 0.11
        fig.add_artist(plt.Line2D([0.075, 0.075], [y - 0.035, y + 0.03], color=GOLD, lw=5))
        fig.text(0.1, y + 0.012, h, fontsize=24, weight="bold", va="center")
        fig.text(0.1, y - 0.022, t, fontsize=17, color=INK2, va="center")
    fig.text(0.075, 0.27, "Which trading “rule” should I\ntest against a coin flip next?", fontsize=32,
             weight="bold", va="top", linespacing=1.2)
    fig.text(0.075, 0.15, "Tell me in the comments.", fontsize=22, color=GOLD_DK, weight="bold")
    return fig


def main():
    OUT.mkdir(exist_ok=True)
    figs = [s1(), s2(), s3(), s4(), s5(), s6(), s7(), s8(), s9()]
    with PdfPages(HERE / "carousel.pdf") as pdf:
        for i, f in enumerate(figs, 1):
            f.savefig(OUT / f"slide-{i:02d}.png", dpi=100, facecolor=BG)
            pdf.savefig(f, facecolor=BG)
            plt.close(f)
    print(f"random walk matched to {rate_2024:.2f} reversals/day: k = {k:.3f}, days with reversal {rw_days:.1%}, "
          f"reversals retracing >= 68% {rw_retr:.1%}, reversals/day {rw_rate:.2f}")


if __name__ == "__main__":
    main()
