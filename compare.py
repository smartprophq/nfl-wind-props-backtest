#!/usr/bin/env python3
"""Compare backtest.py output against the published CSVs and README tables.

Usage:
    python compare.py --out DIR_WITH_NEW_CSVS --published DIR_WITH_PUBLISHED_CSVS

Every published number is compared at its published precision (1 decimal for
percentages, exact integers for game counts, 2 decimals for per-week rates).
A cell matches when round(new, 1) == published.  Nothing is tweaked: this just
reports.  Exit code 0 if every cell matches, 1 otherwise.
"""
import argparse
import math
import os
import sys

import pandas as pd

# Numbers quoted in README.md prose / tables that have no CSV (market, column) ->
# published value.  Confounder table (README "Confounder check").
CONFOUNDER = {  # market: (delta, lo, hi)
    "QB passing yards": (-12.8, -20.3, -5.3),
    "QB completions": (-5.7, -12.7, 1.4),
    "WR/TE receiving yards": (-14.6, -22.9, -6.2),
    "WR/TE receptions": (-6.8, -14.0, 0.5),
    "K kicking points": (-10.8, -20.7, -0.9),
    "K FG made": (-10.5, -24.7, 3.7),
}
# Very windy 20+ (README prose): delta, lo, hi (None = not published)
VERY_WINDY = {
    "QB passing yards": (-18.0, -26.4, -9.5),
    "QB completions": (-16.8, None, None),
    "QB pass attempts": (-12.3, None, None),
    "WR/TE receiving yards": (-13.6, -21.6, -5.7),
    "K FG made": (-4.1, -22.2, 14.0),   # from WEATHER-BACKTEST.md
}
# Breezy 10-14 (WEATHER-BACKTEST.md prose)
BREEZY = {
    "QB passing yards": (-2.8, -5.9, 0.2),
    "QB completions": (-2.3, None, None),
    "WR/TE receiving yards": (-1.2, None, None),
    "K kicking points": (-4.7, -8.4, -1.0),
    "QB passing TDs": (-8.4, -15.1, -1.7),
}
# Indoor vs outdoor calm (prose)
INDOOR = {
    "WR/TE receiving yards": (3.7, 1.4, 6.1),
    "RB receiving yards": (4.0, None, None),
}

misses = []
checked = 0


def check(what, new, pub, nd=1):
    """Compare new (float) against published value pub at nd decimals."""
    global checked
    if pub is None or (isinstance(pub, float) and math.isnan(pub)):
        return
    checked += 1
    if new is None or (isinstance(new, float) and math.isnan(new)) or round(float(new), nd) != round(float(pub), nd):
        misses.append((what, pub, None if new is None else round(float(new), 3)))


def num(x):
    return None if pd.isna(x) else float(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--published", required=True)
    a = ap.parse_args()
    rd = lambda d, f: pd.read_csv(os.path.join(d, f))

    # ---- games per bucket
    new, pub = rd(a.out, "games-per-bucket.csv"), rd(a.published, "games-per-bucket.csv")
    for _, r in pub.iterrows():
        n = new[new.bucket == r.bucket]
        check(f"games[{r.bucket}]", n.games.iloc[0], r.games, 0)
        check(f"per_week[{r.bucket}]", n.per_week.iloc[0], r.per_week, 2)

    # ---- wind CSVs
    for f in ("results-wind15.csv", "results-wind15-19.csv"):
        new, pub = rd(a.out, f).set_index("market"), rd(a.published, f).set_index("market")
        for m, r in pub.iterrows():
            for col in ("delta_pct", "ci95_low", "ci95_high", "over_rate_pct", "over_rate_diff_vs_calm_pp"):
                check(f"{f} | {m} | {col}", new.loc[m, col], num(r[col]))

    # ---- temperature CSV
    new, pub = rd(a.out, "results-temperature.csv"), rd(a.published, "results-temperature.csv")
    new = new.set_index(["market", "temp_bucket_f"])
    for _, r in pub.iterrows():
        k = (r.market, r.temp_bucket_f)
        for col in ("delta_pct", "ci95_low", "ci95_high"):
            check(f"temperature | {k[0]} | {k[1]} | {col}", new.loc[k, col], num(r[col]))
        check(f"temperature | {k[0]} | {k[1]} | games", new.loc[k, "games"], r.games, 0)

    # ---- README / prose-only numbers
    def prose(file, table, label):
        df = rd(a.out, file).set_index("market")
        for m, (d, lo, hi) in table.items():
            check(f"{label} | {m} | delta", df.loc[m, "delta_pct"], d)
            check(f"{label} | {m} | ci95_low", df.loc[m, "ci95_low"], lo)
            check(f"{label} | {m} | ci95_high", df.loc[m, "ci95_high"], hi)

    prose("results-confounder-midscoring.csv", CONFOUNDER, "confounder")
    prose("results-wind20.csv", VERY_WINDY, "wind20+")
    prose("results-breezy.csv", BREEZY, "breezy")
    prose("results-indoor.csv", INDOOR, "indoor")

    print(f"Compared {checked} published cells.")
    if misses:
        print(f"{len(misses)} MISMATCH(ES):")
        for w, p_, n_ in misses:
            print(f"  {w}: published {p_}, new {n_}")
        sys.exit(1)
    print("ALL CELLS MATCH.")


if __name__ == "__main__":
    main()
