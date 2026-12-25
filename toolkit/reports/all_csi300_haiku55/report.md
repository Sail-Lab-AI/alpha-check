# alphacheck audit: AlphaPROBE, Haiku 5.5

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| AlphaPROBE, Haiku 5.5 | 0 | 5.94 | 6.85 | 4.26 | 0.67 | 5.75 | 29.8 | 0.31 |
| AlphaPROBE, Haiku 5.5 | 1 | 5.37 | 6.30 | 5.71 | 0.78 | 3.72 | 27.2 | 0.21 |
| AlphaPROBE, Haiku 5.5 | 2 | 4.22 | 5.58 | 4.19 | 0.87 | 2.76 | 24.7 | 0.17 |
| AlphaPROBE, Haiku 5.5 | 3 | 3.19 | 3.76 | 4.37 | 0.69 | 3.22 | 30.1 | 0.17 |
| AlphaPROBE, Haiku 5.5 | 4 | 4.30 | 4.70 | 3.76 | 0.65 | 0.49 | 28.0 | 0.03 |
| AlphaPROBE, Haiku 5.5 | 5 | 4.26 | 4.97 | 4.11 | 0.70 | 2.53 | 26.2 | 0.15 |
| AlphaPROBE, Haiku 5.5 | 6 | 3.79 | 5.05 | 4.05 | 0.88 | 1.74 | 26.4 | 0.11 |
| AlphaPROBE, Haiku 5.5 | 7 | 4.21 | 4.89 | 4.28 | 0.68 | 2.29 | 31.1 | 0.13 |
| Naive loop, Haiku 5.5 | 0 | 3.92 | 5.66 | 3.48 | 0.56 | 2.82 | 33.1 | 0.15 |
| Naive loop, Haiku 5.5 | 1 | 2.66 | 3.50 | 2.79 | 0.41 | 1.88 | 31.5 | 0.11 |
| Naive loop, Haiku 5.5 | 2 | 2.79 | 3.89 | 3.78 | 0.49 | 1.05 | 33.9 | 0.06 |
| Naive loop, Haiku 5.5 | 3 | 4.05 | 5.51 | 3.57 | 0.51 | 2.32 | 29.0 | 0.13 |
| Naive loop, Haiku 5.5 | 4 | 3.48 | 4.95 | 3.58 | 0.54 | 0.64 | 33.5 | 0.04 |
| Naive loop, Haiku 5.5 | 5 | 4.07 | 5.73 | 3.55 | 0.64 | 2.06 | 31.5 | 0.11 |
| Naive loop, Haiku 5.5 | 6 | 3.72 | 4.66 | 4.41 | 0.59 | -1.16 | 29.3 | -0.07 |
| Naive loop, Haiku 5.5 | 7 | 2.27 | 3.63 | 2.73 | 0.42 | 0.74 | 33.2 | 0.04 |
| Naive loop, Haiku 5.5 | 8 | 3.39 | 4.11 | 3.21 | 0.38 | 2.09 | 30.3 | 0.12 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. AlphaPROBE, Haiku 5.5: mean +0.52 against the seed pool, 6 of 8 runs above it. Naive loop, Haiku 5.5: mean -0.51 against the seed pool, 3 of 9 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Haiku 5.5: 4.41 (sd 0.87, n=8). Naive loop, Haiku 5.5: 3.37 (sd 0.66, n=9). Difference +1.04, Welch t +2.8 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Haiku 5.5: saved order 4.41, mean over random orders 4.34, sd from the order alone 0.74, all passing factors 4.63 (8 pools).
Naive loop, Haiku 5.5: saved order 3.37, mean over random orders 3.46, sd from the order alone 0.50, all passing factors 4.03 (9 pools).
Difference on the shuffled score: +0.89, Welch t +3.3.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Haiku 5.5: sd between runs 0.87 (saved order), 0.58 (averaged over orders); sd from the order within a pool 0.74.
Naive loop, Haiku 5.5: sd between runs 0.66 (saved order), 0.51 (averaged over orders); sd from the order within a pool 0.50.
Difference +1.04: within run-to-run noise (|t| < 2): False; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Haiku 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 4.35 | 1.89 | 8 |
| 75 | 4.76 | 2.61 | 8 |
| 150 | 4.14 | 2.96 | 8 |
| 225 | 4.45 | 3.32 | 8 |
| final | 4.41 | 3.84 | 8 |

Final minus snapshot 15: test +0.06 (sd over runs 1.27); mining-period single-factor rank IC +1.94.

Naive loop, Haiku 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 4.00 | 2.31 | 9 |
| 75 | 2.87 | 4.04 | 9 |
| 150 | 2.66 | 4.59 | 9 |
| 225 | 3.01 | 4.98 | 9 |
| final | 3.37 | 5.34 | 9 |

Final minus snapshot 15: test -0.63 (sd over runs 0.82); mining-period single-factor rank IC +3.03.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (322 days), same pools, no new model calls.
Seed pool: -1.46.
AlphaPROBE, Haiku 5.5: test 4.49, later 0.56 (sd 1.15, n=8).
Naive loop, Haiku 5.5: test 3.43, later -0.05 (sd 0.51, n=9).
Difference on the test period +1.06, later +0.61 (Welch t +1.4); sign kept: True.
Correlation across the 17 runs between test score and later score: 0.25.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Haiku 5.5 | 3.84 | 3.62 | 48.5 | 0.83 | 0.21 | 11.9 | 22.8 |
| Naive loop, Haiku 5.5 | 5.34 | 3.22 | 50.0 | 0.98 | 0.48 | 11.1 | 49.0 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Haiku 5.5: 300 calls, 0.98M input and 0.62M output tokens per run, 0.41 USD at the prices of the manifest.
Naive loop, Haiku 5.5: 300 calls, 0.73M input and 0.35M output tokens per run, 0.25 USD at the prices of the manifest.

Runtime 1785 s on device cuda:0.
