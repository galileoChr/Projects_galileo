# XAUUSD Asian Session, Revisited

**In 2024 I found patterns in gold's Asian session. In 2026 I tested them properly: against a random walk, with
rules written down before looking, on 16 years of CME gold futures. Most of the patterns were noise. One small
effect survived.**

<p align="center">
  <img src="slides/slide-02.png" width="32%" alt="89.6% of days had a reversal; a random walk gives 87%">
  <img src="slides/slide-03.png" width="32%" alt="The 2024 result sits on the random-walk curve">
  <img src="slides/slide-04.png" width="32%" alt="Breakouts continue slightly more often than a coin flip">
</p>

## Results at a glance

| Question | Result | Tested on |
|---|---|---|
| Do most Asian sessions reverse? | Yes, but so does a random walk: 89.6% of days vs 87% simulated | Simulation, [runnable notebook](../Advanced_No_Reversal_Days_Analysis_XAUUSD.ipynb) |
| After a breakout of the Asian range, does price return to the middle first? | No. It kept going **53.9%** of the time [95% CI 51.1–56.7], **57.4%** after early-Asia breakouts | 2022–2026, held-out years |
| Do pullbacks stop at Fibonacci levels? | No. Depths match a random walk; no clustering at 23.6–78.6% (p = 0.61) | 2022–2026, held-out years |
| Does a mean-reversion grid bot have an edge? | 0 of 72 versions profitable after costs; best won 96.5% of baskets but needed 97.4% | 2010–2021 only |
| Is the Asian session choppier than random? | Only at 1-minute scale, which is bid-ask bounce. At 15-minute sampling it moves like a random walk | 2010–2021 only |

"Held-out years" means 2022–2026 were not used to design the test and each test was run on them once.

## The four questions

<table>
<tr>
<td width="50%"><img src="slides/slide-04.png" alt="Breakout question"></td>
<td width="50%"><img src="slides/slide-05.png" alt="Fibonacci question"></td>
</tr>
<tr>
<td><b>Breakouts.</b> When price leaves the Asian range, does it touch the middle of the range first, or an equal
distance further out? A coin flip says 50/50. In 2010–2021 it was a coin flip. In the untouched 2022–2026 years,
breakouts kept going 53.9% of the time (984 breakouts that reached either level, p = 0.007), and 57.4% after early-Asia breakouts
(606 events, Holm-adjusted p = 0.002).</td>
<td><b>Fibonacci.</b> How deep do pullbacks go after a breakout? On 1,160 breakouts in 2022–2026, the share
reaching each depth tracks a same-volatility random walk at every level. Turning points do not cluster at
Fibonacci ratios more than at nearby control levels.</td>
</tr>
<tr>
<td width="50%"><img src="slides/slide-06.png" alt="Grid bot question"></td>
<td width="50%"><img src="slides/slide-07.png" alt="Choppiness question"></td>
</tr>
<tr>
<td><b>A grid bot.</b> A "fade the move, add up to three positions, close on a small rebound" bot, 72 versions
across Asia, London and New York, simulated with conservative fills and commissions. High win rates, but every
version needed an even higher one. One stopped-out basket erases dozens of small wins.</td>
<td><b>Choppiness.</b> Measured every minute, gold looks like it keeps reversing (variance ratio about 0.88–0.92).
Sampled every 15 minutes, every session is at about 0.99, a random walk. The 1-minute effect is trades
alternating between bid and ask: a cost to traders, not an edge.</td>
</tr>
</table>

## How the study was run

<p align="center"><img src="slides/slide-08.png" width="45%" alt="Four rules"></p>

1. **Compare with a coin flip.** Every rate is shown next to what a random walk with the same volatility would give.
2. **Write the rules first.** Session times, breakout definitions, thresholds and tests were frozen in a protocol
   file, and committed, before any result was computed.
3. **Keep years untouched.** Designed on 2010–2021; the final test ran once on 2022–2026.
4. **Count the costs, and correct for many tests.** Intervals come from a block bootstrap; families of tests use
   Holm or Benjamini–Hochberg corrections.

## What's in this folder

| File | What it is |
|---|---|
| [`../Advanced_No_Reversal_Days_Analysis_XAUUSD.ipynb`](../Advanced_No_Reversal_Days_Analysis_XAUUSD.ipynb) | The main notebook: the whole study, plus the random-walk test, which runs in Colab with no data |
| [`results_summary.json`](results_summary.json) | The aggregate results behind every chart (no price data) |
| [`slides/`](slides) and [`carousel.pdf`](carousel.pdf) | The nine charts above, as images and as one PDF |
| [`make_slides.py`](make_slides.py), [`baseline.py`](baseline.py) | Code that draws the slides and runs the simulation |

## Data and limits

- **Data:** CME COMEX gold futures (GC), 1-minute bars, June 2010 to November 2026, from Databento. The front
  contract is chosen by the previous day's volume. Price data is licensed and is not included here. Only
  aggregate results are published.
- The 2024 notebook used XAUUSD hourly bars from an MT5 indicator, so its exact zigzag settings are unknown. The
  simulation matches them on reversals per day rather than guessing.
- The breakout result is a small statistical effect. It has not been tested with trading costs and is not a
  trading recommendation. The grid-bot and choppiness results cover 2010–2021 only; their held-out check is pending.
- The analysis was done in a private research codebase. This folder publishes the results and a reproducible
  piece of the method.

The 2024 notebook, [Advanced_No_Reversal_Days_Analysis_XAUUSD.ipynb](../Advanced_No_Reversal_Days_Analysis_XAUUSD.ipynb), has been
rewritten as this study at the same link. The [2024 version](https://github.com/galileoChr/Projects_galileo/blob/113b003af2872e412936f513ab9593049ec72069/Advanced_No_Reversal_Days_Analysis_XAUUSD.ipynb) is kept in the repo history.
