"""Random-walk baseline for the 2024 'no-reversal days' statistics (no market data needed)."""
import numpy as np


def zigzag(price, threshold):
    """Threshold zigzag on closes. Returns pivot prices, pivot bars and the bar where each pivot was confirmed."""
    piv, piv_bar, conf_bar = [], [], []
    direction, ext, ext_bar = 0, price[0], 0
    lo, lo_bar, hi, hi_bar = price[0], 0, price[0], 0
    for t, p in enumerate(price):
        if direction == 0:
            if p > hi: hi, hi_bar = p, t
            if p < lo: lo, lo_bar = p, t
            if hi - lo >= threshold:
                direction = 1 if hi_bar > lo_bar else -1
                start, sbar = (lo, lo_bar) if direction == 1 else (hi, hi_bar)
                piv.append(start); piv_bar.append(sbar); conf_bar.append(t)
                ext, ext_bar = (hi, hi_bar) if direction == 1 else (lo, lo_bar)
            continue
        if direction == 1:
            if p > ext: ext, ext_bar = p, t
            elif ext - p >= threshold:
                piv.append(ext); piv_bar.append(ext_bar); conf_bar.append(t)
                direction, ext, ext_bar = -1, p, t
        else:
            if p < ext: ext, ext_bar = p, t
            elif p - ext >= threshold:
                piv.append(ext); piv_bar.append(ext_bar); conf_bar.append(t)
                direction, ext, ext_bar = 1, p, t
    return np.array(piv), np.array(piv_bar), np.array(conf_bar)


def session_stats(days=4000, bars_per_day=24, session=(1, 10), k=1.0, seed=0):
    """Share of days with >= 1 reversal confirmed inside the session, and share of reversals that later
    retrace >= 68% of the previous swing. Hourly steps ~ N(0, 1); zigzag threshold k (in hourly sigmas)."""
    rng = np.random.default_rng(seed)
    price = np.cumsum(rng.normal(0, 1, days * bars_per_day))
    piv, _, conf = zigzag(price, k)
    legs = np.abs(np.diff(piv))
    hour = conf % bars_per_day
    inside = (hour >= session[0]) & (hour < session[1])
    day = conf // bars_per_day
    days_with = len(np.unique(day[inside]))
    # pivot i confirmed -> swing i-1 (piv[i-1]->piv[i]) ended; retracement = next swing / that swing
    idx = np.flatnonzero(inside)
    idx = idx[(idx >= 1) & (idx + 1 < len(piv))]
    retr = legs[idx] / legs[idx - 1]
    return days_with / days, float(np.mean(retr >= 0.68)), len(idx) / days


if __name__ == "__main__":
    for k in (0.5, 1, 1.5, 2, 2.5, 3, 4):
        d, r, n = session_stats(k=k)
        print(f"k={k}: days with reversal {d:.1%}, reversals retracing >=68% {r:.1%}, reversals/day {n:.2f}")
