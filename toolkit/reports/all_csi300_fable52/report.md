# alphacheck audit: AlphaPROBE, Fable 5.2

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C6: the sign of the difference to the baseline changes after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| AlphaPROBE, Fable 5.2 | 0 | 4.89 | 6.42 | 5.30 | 0.59 | 4.56 | 22.6 | 0.26 |
| AlphaPROBE, Fable 5.2 | 1 | 4.26 | 5.87 | 5.07 | 0.40 | 4.43 | 25.7 | 0.25 |
| AlphaPROBE, Fable 5.2 | 2 | 4.13 | 5.26 | 4.68 | 0.74 | 3.73 | 23.0 | 0.21 |
| AlphaPROBE, Fable 5.2 | 3 | 5.90 | 8.04 | 5.24 | 0.76 | 7.44 | 19.4 | 0.44 |
| AlphaPROBE, Fable 5.2 | 4 | 5.06 | 6.21 | 4.40 | 0.60 | 3.18 | 22.2 | 0.19 |
| AlphaPROBE, Fable 5.2 | 5 | 4.42 | 5.74 | 4.26 | 0.88 | 2.86 | 22.6 | 0.17 |
| AlphaPROBE, Fable 5.2 | 6 | 4.26 | 5.38 | 4.66 | 0.57 | 3.41 | 26.6 | 0.19 |
| AlphaPROBE, Fable 5.2 | 7 | 4.95 | 6.87 | 4.39 | 0.82 | 4.91 | 23.9 | 0.28 |
| Naive loop, Fable 5.2 | 0 | 5.92 | 7.90 | 5.80 | 0.75 | 5.04 | 24.9 | 0.29 |
| Naive loop, Fable 5.2 | 1 | 7.27 | 10.05 | 5.50 | 0.82 | 8.90 | 15.5 | 0.60 |
| Naive loop, Fable 5.2 | 2 | 7.28 | 9.06 | 5.98 | 1.09 | 10.78 | 18.1 | 0.65 |
| Naive loop, Fable 5.2 | 3 | 4.74 | 6.69 | 5.11 | 0.53 | 2.66 | 28.2 | 0.15 |
| Naive loop, Fable 5.2 | 4 | 7.19 | 9.11 | 5.02 | 0.76 | 8.70 | 22.9 | 0.48 |
| Naive loop, Fable 5.2 | 5 | 5.60 | 6.82 | 6.01 | 1.05 | 3.26 | 25.4 | 0.19 |
| Naive loop, Fable 5.2 | 6 | 4.29 | 5.27 | 4.90 | 0.64 | 3.13 | 34.4 | 0.15 |
| Naive loop, Fable 5.2 | 7 | 5.65 | 7.20 | 5.60 | 0.43 | 4.02 | 30.4 | 0.22 |
| Naive loop, Fable 5.2 | 8 | 4.98 | 6.58 | 5.24 | 0.90 | 3.60 | 28.0 | 0.20 |
| Naive loop, Fable 5.2 | 9 | 5.36 | 7.70 | 4.57 | 0.78 | 5.79 | 18.5 | 0.37 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. AlphaPROBE, Fable 5.2: mean +0.85 against the seed pool, 8 of 8 runs above it. Naive loop, Fable 5.2: mean +1.94 against the seed pool, 10 of 10 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Fable 5.2: 4.73 (sd 0.59, n=8). Naive loop, Fable 5.2: 5.83 (sd 1.09, n=10). Difference -1.10, Welch t -2.7 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Fable 5.2: saved order 4.73, mean over random orders 4.75, sd from the order alone 0.67, all passing factors 5.06 (8 pools).
Naive loop, Fable 5.2: saved order 5.83, mean over random orders 5.37, sd from the order alone 0.78, all passing factors 6.00 (10 pools).
Difference on the shuffled score: -0.62, Welch t -3.0.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Fable 5.2: sd between runs 0.59 (saved order), 0.41 (averaged over orders); sd from the order within a pool 0.67.
Naive loop, Fable 5.2: sd between runs 1.09 (saved order), 0.48 (averaged over orders); sd from the order within a pool 0.78.
Difference -1.10: within run-to-run noise (|t| < 2): False; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Fable 5.2:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.17 | 1.85 | 8 |
| 75 | 5.14 | 2.25 | 8 |
| 150 | 4.85 | 2.51 | 8 |
| 225 | 4.82 | 2.69 | 8 |
| final | 4.73 | 2.82 | 8 |

Final minus snapshot 15: test -0.43 (sd over runs 0.48); mining-period single-factor rank IC +0.97.

Naive loop, Fable 5.2:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.16 | 2.06 | 10 |
| 75 | 5.59 | 2.38 | 10 |
| 150 | 5.85 | 2.54 | 10 |
| 225 | 6.13 | 2.66 | 10 |
| final | 5.83 | 2.76 | 10 |

Final minus snapshot 15: test +0.66 (sd over runs 1.33); mining-period single-factor rank IC +0.70.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (322 days), same pools, no new model calls.
Seed pool: -1.46.
AlphaPROBE, Fable 5.2: test 4.82, later 0.14 (sd 2.26, n=8).
Naive loop, Fable 5.2: test 5.89, later -2.64 (sd 1.28, n=10).
Difference on the test period -1.07, later +2.78 (Welch t +3.1); sign kept: False.
Correlation across the 18 runs between test score and later score: -0.17.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Fable 5.2 | 2.82 | 3.29 | 44.5 | 0.85 | 0.20 | 16.9 | 21.0 |
| Naive loop, Fable 5.2 | 2.76 | 4.80 | 33.6 | 0.96 | 0.23 | 13.9 | 20.4 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Fable 5.2: 300 calls, 1.03M input and 0.72M output tokens per run, 36.88 USD at the prices of the manifest.
Naive loop, Fable 5.2: 300 calls, 0.75M input and 0.39M output tokens per run, 21.49 USD at the prices of the manifest.

Runtime 1354 s on device cuda:0.
