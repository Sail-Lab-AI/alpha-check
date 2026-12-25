# alphacheck audit: AlphaPROBE, Opus 5.5

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| AlphaPROBE, Opus 5.5 | 0 | 3.48 | 3.86 | 4.28 | 0.59 | 1.55 | 28.4 | 0.09 |
| AlphaPROBE, Opus 5.5 | 1 | 3.59 | 5.13 | 3.94 | 0.87 | 1.00 | 23.1 | 0.06 |
| AlphaPROBE, Opus 5.5 | 2 | 3.84 | 4.34 | 3.29 | 0.89 | 1.15 | 23.8 | 0.07 |
| AlphaPROBE, Opus 5.5 | 3 | 5.41 | 6.61 | 4.54 | 0.58 | 5.18 | 22.8 | 0.30 |
| AlphaPROBE, Opus 5.5 | 4 | 2.36 | 2.81 | 3.47 | 0.70 | -0.73 | 31.4 | -0.04 |
| AlphaPROBE, Opus 5.5 | 5 | 4.23 | 4.91 | 3.95 | 0.73 | 3.11 | 24.9 | 0.18 |
| AlphaPROBE, Opus 5.5 | 6 | 2.83 | 3.41 | 4.01 | 0.56 | 0.62 | 30.4 | 0.04 |
| AlphaPROBE, Opus 5.5 | 7 | 4.10 | 4.55 | 4.57 | 0.67 | 4.50 | 31.8 | 0.24 |
| Naive loop, Opus 5.5 | 0 | 3.28 | 4.61 | 4.64 | 0.82 | 2.67 | 25.9 | 0.16 |
| Naive loop, Opus 5.5 | 1 | 4.35 | 6.02 | 4.29 | 0.63 | 4.65 | 26.0 | 0.26 |
| Naive loop, Opus 5.5 | 2 | 4.99 | 6.42 | 4.79 | 0.43 | 2.52 | 29.3 | 0.14 |
| Naive loop, Opus 5.5 | 3 | 4.55 | 6.42 | 5.04 | 0.33 | 1.56 | 32.4 | 0.08 |
| Naive loop, Opus 5.5 | 4 | 4.53 | 5.71 | 4.67 | 0.41 | 0.57 | 27.5 | 0.03 |
| Naive loop, Opus 5.5 | 5 | 5.62 | 7.73 | 4.82 | 0.69 | 3.55 | 28.5 | 0.20 |
| Naive loop, Opus 5.5 | 6 | 5.08 | 6.52 | 4.91 | 0.67 | 5.42 | 24.3 | 0.31 |
| Naive loop, Opus 5.5 | 7 | 4.70 | 5.99 | 5.50 | 0.58 | 1.17 | 30.3 | 0.06 |
| Naive loop, Opus 5.5 | 8 | 3.89 | 5.14 | 4.04 | 0.37 | 3.43 | 26.2 | 0.19 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. AlphaPROBE, Opus 5.5: mean -0.16 against the seed pool, 3 of 8 runs above it. Naive loop, Opus 5.5: mean +0.67 against the seed pool, 8 of 9 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Opus 5.5: 3.73 (sd 0.93, n=8). Naive loop, Opus 5.5: 4.55 (sd 0.68, n=9). Difference -0.82, Welch t -2.1 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Opus 5.5: saved order 3.73, mean over random orders 4.01, sd from the order alone 0.70, all passing factors 4.63 (8 pools).
Naive loop, Opus 5.5: saved order 4.55, mean over random orders 4.74, sd from the order alone 0.55, all passing factors 4.54 (9 pools).
Difference on the shuffled score: -0.74, Welch t -3.4.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Opus 5.5: sd between runs 0.93 (saved order), 0.46 (averaged over orders); sd from the order within a pool 0.70.
Naive loop, Opus 5.5: sd between runs 0.68 (saved order), 0.42 (averaged over orders); sd from the order within a pool 0.55.
Difference -0.82: within run-to-run noise (|t| < 2): False; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Opus 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 4.37 | 1.91 | 8 |
| 75 | 4.39 | 2.43 | 8 |
| 150 | 4.35 | 2.76 | 8 |
| 225 | 3.84 | 3.01 | 8 |
| final | 3.73 | 3.26 | 8 |

Final minus snapshot 15: test -0.64 (sd over runs 0.92); mining-period single-factor rank IC +1.34.

Naive loop, Opus 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 4.25 | 2.55 | 9 |
| 75 | 4.99 | 3.84 | 9 |
| 150 | 4.49 | 4.93 | 9 |
| 225 | 4.56 | 5.43 | 9 |
| final | 4.55 | 5.88 | 9 |

Final minus snapshot 15: test +0.30 (sd over runs 0.71); mining-period single-factor rank IC +3.33.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (322 days), same pools, no new model calls.
Seed pool: -1.46.
AlphaPROBE, Opus 5.5: test 3.80, later -0.20 (sd 1.27, n=8).
Naive loop, Opus 5.5: test 4.63, later -0.06 (sd 1.10, n=9).
Difference on the test period -0.84, later -0.15 (Welch t -0.3); sign kept: True.
Correlation across the 17 runs between test score and later score: 0.38.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Opus 5.5 | 3.26 | 3.11 | 48.1 | 0.78 | 0.20 | 16.5 | 23.8 |
| Naive loop, Opus 5.5 | 5.88 | 4.80 | 49.8 | 0.99 | 0.52 | 20.2 | 49.6 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Opus 5.5: 300 calls, 1.01M input and 0.30M output tokens per run, 9.96 USD at the prices of the manifest.
Naive loop, Opus 5.5: 298 calls, 0.79M input and 0.19M output tokens per run, 6.93 USD at the prices of the manifest.

Runtime 1810 s on device cuda:0.
