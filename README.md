# nfl-wind-props-backtest

How much do wind and cold change NFL player production? A backtest of 12 regular seasons (2014-2025) of open nflverse data, built to back the weather tags on [SmartProp.net](https://smartprop.net/).

**Status: code, method and results.** `backtest.py` rebuilds every number below from open nflverse data in about 2 seconds, and `compare.py` checks the output against the published CSVs (all 256 published values matched in November 2026; 254 of 256 on 2 December 2026 after a small nflverse data revision, see "Verification"). See [Code](#code).

This is historical research. It is not betting advice and not a prediction for any player or game. 21+ where legal. Problem gambling help: 1-800-GAMBLER.

## What this is

For every regular-season NFL game from 2014 to 2025, we compared each player's production in that game with the same player's season norm, then grouped games by recorded wind and temperature. The question: when wind is 15+ mph, how far below their norm do passers, receivers and kickers run, and does the effect hold up under a basic confounder check?

Headline (wind 15+ mph vs calm, 236 games): QB passing yards ran about 10.7% below season norm (95% interval -14.9 to -6.6), WR/TE receiving yards about 9.7% below, QB completions about 7.6% below.

## Data sources

| Data | Source | License |
|---|---|---|
| Schedules, roof, temperature, wind | nflverse `games.csv` from the nfldata repo: https://github.com/nflverse/nfldata | CC BY 4.0 |
| Player-week stats (QB, RB, WR, TE, K), 2014-2025 | nflverse `stats_player_week_{season}.csv`, `stats_player` release: https://github.com/nflverse/nflverse-data/releases | CC BY 4.0 |
| Project home | https://nflverse.com/ | |

Credit: data by [nflverse](https://nflverse.com/), used under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). nflverse did not review or endorse this analysis.

Data facts:
- 3,151 regular-season games, 2014-2025. Roof: outdoors 2,214, dome 468, closed 414, open 55. Indoor = dome or closed; outdoor = outdoors or open.
- 73,718 player-games kept (QB, RB, WR, TE, K). Rows join to games on `game_id` with 0 unmatched.
- The data has no weather text and no precipitation, so rain and snow were not analyzed.
- 178 outdoor games with blank temperature or wind were excluded from the wind and temperature buckets.

## Method

- **Buckets.** Indoor; outdoor wind calm (0-9 mph), breezy (10-14), windy (15-19), very windy (20+), plus a combined 15+; outdoor temperature <=25, 26-40, 41-79, 80+ (F).
- **Baseline.** The player's season mean of that stat excluding the current game (leave-one-out), requiring at least 4 other games that season. Each market has a minimum baseline to avoid dividing by small numbers (for example QB passing yards at least 100, WR/TE receiving yards at least 20, kicker field goals made at least 0.5).
- **Effect.** The mean of (stat - baseline) / baseline across player-games in the bucket.
- **Over rate.** Share of player-games with a stat above floor(baseline) + 0.5. This is a proxy line, not a sportsbook line, so over rates are not true hit rates.
- **Delta.** Bucket effect minus the reference bucket's effect. Reference is outdoor calm for wind and indoor; outdoor 41-79 F for temperature.
- **Intervals.** 95% intervals use game-clustered standard errors (player-games in the same game are correlated), normal approximation.
- **Confounder check.** Wind 15+ vs calm, both restricted to games where both teams' season points per game fall in the middle 50% of team-seasons (19.7 to 25.9 points per game).
- **Bar for "meets bar".** |delta| at least 5%, 95% interval excludes 0, and at least 150 distinct games in the bucket.
- **Multiple comparisons.** About 14 markets x 11 buckets is roughly 150 tests, so a handful of false positives at the 5% level are expected. Only results that are consistent across buckets and make mechanical sense should be trusted.

Full write-up: https://smartprop.net/methodology/

## Results

All numbers are percent differences vs the reference bucket. Full tables are in the CSV files in this repository: [`results-wind15.csv`](results-wind15.csv), [`results-wind15-19.csv`](results-wind15-19.csv), [`results-temperature.csv`](results-temperature.csv), [`games-per-bucket.csv`](games-per-bucket.csv).

### Games per bucket

| Bucket | Games | Per week |
|---|---|---|
| Indoor | 882 | 4.22 |
| Calm 0-9 | 1,399 | 6.69 |
| Breezy 10-14 | 456 | 2.18 |
| Windy 15-19 | 184 | 0.88 |
| Very windy 20+ | 52 | 0.25 |
| Windy 15+ combined | 236 | 1.13 |
| Temp <=25 | 55 | 0.26 |
| Temp 26-40 | 291 | 1.39 |
| Temp 41-79 | 1,480 | 7.08 |
| Temp 80+ | 265 | 1.27 |
| Wind 15+ and mid-scoring teams | 45 | 0.22 |

(209 regular-season weeks in total.)

### Wind 15+ mph vs calm (236 games)

| Market | Delta | 95% CI | Over rate vs proxy line (diff vs calm, pp) | Verdict |
|---|---|---|---|---|
| QB passing yards | -10.7 | -14.9, -6.6 | 37.4 (-14.1) | meets bar |
| QB completions | -7.6 | -11.3, -3.9 | 40.7 (-9.4) | meets bar |
| QB pass attempts | -4.4 | -7.9, -1.0 | 41.4 (-7.3) | below 5% |
| QB passing TDs | -7.9 | -17.8, 2.0 | 42.1 (-3.3) | CI includes 0 |
| WR/TE receptions | -5.0 | -8.1, -1.8 | 40.1 (-2.4) | borderline (rounds to exactly 5.0) |
| WR/TE receiving yards | -9.7 | -13.7, -5.6 | 36.5 (-4.5) | meets bar |
| K FG made | -6.6 | -14.2, 1.0 | 40.9 (-4.9) | CI includes 0 |
| K kicking points | -7.8 | -12.6, -3.0 | 42.1 (-5.5) | meets bar |

Also tested, no effect found: QB rushing yards (-0.3) and carries (-2.1); RB rush yards (-2.2) and carries (+1.9); RB receptions (-4.3) and receiving yards (+1.1), all with intervals including 0.

### Wind 15-19 mph vs calm (184 games)

| Market | Delta | 95% CI | Over rate vs proxy line (diff vs calm, pp) | Verdict |
|---|---|---|---|---|
| QB passing yards | -8.6 | -13.2, -4.1 | 39.7 (-11.7) | meets bar |
| QB completions | -4.9 | -8.8, -1.0 | 42.4 (-7.7) | just under 5% |
| QB pass attempts | -2.1 | -5.9, 1.6 | 42.8 (-6.0) | no |
| QB passing TDs | -6.2 | -16.9, 4.6 | 43.6 (-1.7) | CI includes 0 |
| RB rush yards | -3.6 | -9.8, 2.7 | 42.2 (-0.5) | no |
| RB receptions | -7.1 | -13.6, -0.7 | 36.9 (-4.2) | numerically meets bar, treated as noise (not repeated in 15+) |
| WR/TE receptions | -3.9 | -7.4, -0.5 | 40.9 (-1.6) | below 5% |
| WR/TE receiving yards | -8.5 | -13.0, -4.0 | 37.3 (-3.7) | meets bar |
| K FG made | -7.3 | -15.3, 0.7 | 39.8 (-6.0) | CI includes 0 |
| K kicking points | -8.0 | -13.3, -2.8 | 42.2 (-5.4) | meets bar |

### Very windy 20+ mph (52 games)

Fails the 150-game bar for every market, so it is not reported as its own tier. Direction is consistent with the 15+ results: QB passing yards -18.0 (-26.4, -9.5), QB completions -16.8, QB attempts -12.3, WR/TE receiving yards -13.6 (-21.6, -5.7).

### Temperature vs outdoor 41-79 F

Delta [95% CI]. Games: 26-40 F = 291, <=25 F = 55, 80+ F = 265.

| Market | 26-40 F | <=25 F | 80+ F |
|---|---|---|---|
| QB passing yards | -3.4 [-7.2, 0.4] | -8.6 [-16.6, -0.5] | +1.5 [-2.4, 5.4] |
| QB completions | -4.1 [-7.4, -0.7] | -8.4 [-14.3, -2.6] | +0.9 |
| QB passing TDs | +4.7 [-4.6, 13.9] | -20.9 [-35.6, -6.2] | +9.6 [0.3, 18.9] |
| RB rush yards | +7.3 [2.0, 12.5] | +7.4 [-3.6, 18.4] | -1.5 |
| RB carries | +5.8 [2.3, 9.4] | +5.3 [-1.2, 11.8] | -2.0 |
| WR/TE receptions | -0.5 | -8.5 [-14.4, -2.7] | -0.5 |
| WR/TE receiving yards | -1.8 [-5.5, 2.0] | -10.6 [-17.8, -3.4] | +1.1 |
| K FG made | -13.1 [-20.1, -6.1] | -7.2 [-22.6, 8.2] | -1.5 |
| K kicking points | -8.7 [-13.1, -4.4] | -9.5 [-19.5, 0.5] | +1.9 |

Reading it:
- Kickers at 26-40 F meet the bar: FG made -13.1%, kicking points -8.7%.
- The <=25 F bucket has only 55 games, so nothing there can meet the bar, though the WR/TE and QB completion signs match the wind results.
- RB rushing and carries are higher at 26-40 F and technically meet the bar, but this most likely reflects game script and selection, not a clean weather effect.
- QB passing TDs at 80+ F (+9.6, interval touching zero, no supporting move in yards or attempts) is treated as noise.

### Confounder check: wind 15+ vs calm, mid-scoring teams only (45 games vs 336 calm)

| Market | Delta [95% CI] |
|---|---|
| QB passing yards | -12.8 [-20.3, -5.3] |
| QB completions | -5.7 [-12.7, 1.4] |
| WR/TE receiving yards | -14.6 [-22.9, -6.2] |
| WR/TE receptions | -6.8 [-14.0, 0.5] |
| K kicking points | -10.8 [-20.7, -0.9] |
| K FG made | -10.5 [-24.7, 3.7] |

Same direction and at least the same size as the full sample, so the wind effect is not simply weak offenses playing in wind. With 45 games this cannot meet the formal bar and is supporting evidence only. The leave-one-out player baseline already adjusts for team and offense quality.

### What did not hold up

- QB passing TDs (very noisy; interval includes 0 at 15+).
- RB receptions at 15-19 mph (not repeated at 15+).
- Breezy winds (10-14 mph): only a non-monotonic QB TD result that looks like a false positive.
- Indoor "boost": nothing meets the bar (largest was WR/TE receiving yards +3.7, interval 1.4 to 6.1).
- Very windy as its own tier (52 games).

## Limitations

- Wind and temperature are the schedule's recorded game-time values (one number per game). A forecast made days ahead is noisier, so a forecast-based tag will have a weaker real effect.
- No precipitation, wind direction or gusts in the data. Domes and closed roofs count as indoor; open retractable roofs count as outdoor.
- Player-games exist only where a stat row exists in nflverse, so baselines skew slightly toward active games.
- Leave-one-out baselines and the x.5 proxy line are not real sportsbook lines; over rates are not true hit rates.
- Season baselines include games played in weather, a small contamination for players who often play outdoors in cold or wind.
- No adjustment for injuries or quarterback changes; opposing defense is not modeled.
- About 150 comparisons, so some spurious results are expected.
- The mid-scoring control has only 45 games.
- The 2025 season is treated as complete.

## Code

`backtest.py` reproduces every number in this repository from open nflverse data (Python 3.12, numpy and pandas only). It was written after the original one-off analysis script was lost, and it matches the published CSVs and README tables to their published precision (see "Verification").

### Run it

```
python -m venv venv
venv/Scripts/activate        # Windows; on macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

mkdir data
curl -L -o data/games.csv https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv
# PowerShell:  2014..2025 | % { Invoke-WebRequest "https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_$_.csv" -OutFile "data/stats_player_week_$_.csv" }
# bash:        for y in $(seq 2014 2025); do curl -L -o data/stats_player_week_$y.csv https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_$y.csv; done

python backtest.py --data data --out out
python compare.py --out out --published .
```

`backtest.py` needs `games.csv` and `stats_player_week_2014.csv` to `stats_player_week_2025.csv` in the data folder, writes the result CSVs to the out folder, and does not download anything. Runtime is about 2 seconds on a laptop (plus download time, about 100 MB of data). Write the output to a separate folder rather than over the published CSVs, so `compare.py` can diff the two.

Output files: `games-per-bucket.csv`, `results-wind15.csv`, `results-wind15-19.csv`, `results-temperature.csv` (same tables as the published CSVs, but with full-precision numbers and extra count columns), plus `results-confounder-midscoring.csv`, `results-wind20.csv`, `results-breezy.csv`, `results-indoor.csv` for the numbers quoted in the text.

### Implementation notes

- Games: `games.csv` rows with `game_type == REG`, seasons 2014-2025 (3,151). Players: `position` in QB, RB, WR, TE, K and `season_type == REG` (73,718 rows, all matched to a game on `game_id`).
- nflverse column mapping: passing yards `passing_yards`, completions `completions`, attempts `attempts`, pass TDs `passing_tds`, rushing `rushing_yards` and `carries`, receiving `receptions` and `receiving_yards`, field goals `fg_made`. There is no kicking-points column, so kicking points = `3 * fg_made + pat_made`.
- Markets use the player's listed position: QB markets on QBs only, RB on RBs, WR/TE on WRs and TEs together, K on kickers.
- Baseline: per player and season, mean of the stat over all other regular-season rows for that player (at least 4 others), then the per-market minimum baseline below.
- Minimum baseline per market: QB passing yards 100, QB completions 10, QB attempts 15, QB passing TDs 0.5, QB rushing yards 10, QB carries 2, RB rush yards 20, RB carries 6, RB receptions 1.5, RB receiving yards 10, WR/TE receptions 2, WR/TE receiving yards 20, K FG made 0.5, K kicking points 4. Only QB passing yards, WR/TE receiving yards and K FG made were documented in the original notes. The rest were inferred: each was searched over a grid and the value that reproduces every published number for that market was kept. For the markets with many published cells the value is uniquely identified; QB rushing yards, QB carries and RB receiving yards rest on only one or two published cells, so treat those three as the weakest inferences. They do not affect any headline result.
- Cluster standard error: player-game effects are summed within each game, the variance of the bucket mean is the sum of squared within-game deviations divided by n squared, multiplied by G/(G-1) for G games; the variances of the bucket and the reference add (they share no games). The G/(G-1) factor was needed to reproduce the published intervals for small buckets such as <=25 F.
- Mid-scoring band: team-season points per game (regular season), cut points taken at sorted index floor(n/4) and floor(3n/4) of the 384 team-seasons (19.71 and 25.94), inclusive. This gives the published 45 games (wind 15+) and 336 (calm); an interpolated quantile gives 44 and 329.
- Weeks: 209 distinct season-week pairs; per-week figures are games divided by 209.

### Verification

`compare.py` diffs the output against the four published CSVs and the other figures quoted in the README (confounder table, 20+ mph, breezy, indoor): 256 published values compared at their published precision (1 decimal for percentages, exact for game counts), all matching. It was run against nflverse data downloaded in November 2026 and showed no data drift: the 2025 season and earlier seasons give the same numbers as the original run.

**Rerun on 2 December 2026:** nflverse had revised some earlier player-week rows, so the player-games count is now 73,743 (was 73,718), and 254 of the 256 published values still match. The two that moved are both RB receiving yards, by 0.1 point: wind 15+ goes from +1.1% to +1.0%, and indoor from +4.0% to +3.9%. Neither is a headline result and no conclusion changes. The CSVs above are kept as originally published; rerun `backtest.py` to get current values. A write-up of the same analysis was published on Open Source Football on 2 December 2026: [How much does wind cut NFL passing production?](https://opensourcefootball.com/posts/2026-12-02-nfl-wind-and-player-production/)

Game-level precipitation, gusts and wind direction for every NFL game 2014–2026: [smartprophq/nfl-game-weather](https://github.com/smartprophq/nfl-game-weather).

## License

- Code (`backtest.py`, `compare.py`): MIT, see LICENSE.
- Text, tables and CSVs in this repository: CC BY 4.0, with attribution to SmartProp.net and to nflverse for the underlying data.

## Contact

Harrison Spielman, SmartProp.net. info@smartprop.net. X: [@SmartPropHQ](https://x.com/SmartPropHQ). Method page: https://smartprop.net/methodology/
