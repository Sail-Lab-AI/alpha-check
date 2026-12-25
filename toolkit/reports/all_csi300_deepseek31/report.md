# alphacheck audit: AlphaPROBE, DeepSeek V3.1

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C6: the sign of the difference to the baseline changes after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| AlphaPROBE, DeepSeek V3.1 | 0 | 4.45 | 5.53 | 5.15 | 0.65 | 3.60 | 29.0 | 0.20 |
| AlphaPROBE, DeepSeek V3.1 | 1 | 5.25 | 7.20 | 4.73 | 0.53 | 4.30 | 27.1 | 0.25 |
| AlphaPROBE, DeepSeek V3.1 | 2 | 5.31 | 6.72 | 4.72 | 0.79 | 4.69 | 29.9 | 0.25 |
| Naive loop, DeepSeek V3.1 | 0 | 3.73 | 4.84 | 3.40 | 0.47 | 1.70 | 29.8 | 0.10 |
| Naive loop, DeepSeek V3.1 | 1 | 3.90 | 5.10 | 3.29 | 0.52 | 3.20 | 32.2 | 0.17 |
| Naive loop, DeepSeek V3.1 | 2 | 3.65 | 4.81 | 3.31 | 0.44 | 2.79 | 29.4 | 0.15 |
| Naive loop, DeepSeek V3.1 | 3 | 2.96 | 4.00 | 3.03 | 0.43 | 1.88 | 31.2 | 0.10 |
| Naive loop, DeepSeek V3.1 | 4 | 2.09 | 2.74 | 3.15 | 0.38 | 1.51 | 33.2 | 0.08 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. AlphaPROBE, DeepSeek V3.1: mean +1.12 against the seed pool, 3 of 3 runs above it. Naive loop, DeepSeek V3.1: mean -0.62 against the seed pool, 1 of 5 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, DeepSeek V3.1: 5.00 (sd 0.48, n=3). Naive loop, DeepSeek V3.1: 3.27 (sd 0.75, n=5). Difference +1.74, Welch t +4.0 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, DeepSeek V3.1: saved order 5.00, mean over random orders 4.87, sd from the order alone 0.66, all passing factors 5.10 (3 pools).
Naive loop, DeepSeek V3.1: saved order 3.27, mean over random orders 3.23, sd from the order alone 0.45, all passing factors 3.32 (5 pools).
Difference on the shuffled score: +1.63, Welch t +10.3.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, DeepSeek V3.1: sd between runs 0.48 (saved order), 0.25 (averaged over orders); sd from the order within a pool 0.66.
Naive loop, DeepSeek V3.1: sd between runs 0.75 (saved order), 0.15 (averaged over orders); sd from the order within a pool 0.45.
Difference +1.74: within run-to-run noise (|t| < 2): False; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

AlphaPROBE, DeepSeek V3.1:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.07 | 2.22 | 3 |
| 75 | 5.50 | 3.18 | 3 |
| 150 | 5.44 | 3.75 | 3 |
| 225 | 4.75 | 3.96 | 3 |
| final | 5.00 | 4.25 | 3 |

Final minus snapshot 15: test -0.07 (sd over runs 0.95); mining-period single-factor rank IC +2.04.

Naive loop, DeepSeek V3.1:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 4.16 | 2.36 | 5 |
| 75 | 3.91 | 3.23 | 5 |
| 150 | 3.66 | 3.50 | 5 |
| 225 | 3.81 | 3.72 | 5 |
| final | 3.27 | 3.92 | 5 |

Final minus snapshot 15: test -0.89 (sd over runs 0.88); mining-period single-factor rank IC +1.56.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (322 days), same pools, no new model calls.
Seed pool: -1.46.
AlphaPROBE, DeepSeek V3.1: test 5.10, later -1.17 (sd 1.38, n=3).
Naive loop, DeepSeek V3.1: test 3.32, later -0.08 (sd 0.82, n=5).
Difference on the test period +1.78, later -1.09 (Welch t -1.2); sign kept: False.
Correlation across the 8 runs between test score and later score: -0.70.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, DeepSeek V3.1 | 4.25 | 3.85 | 49.7 | 0.95 | 0.24 | 10.1 | 29.7 |
| Naive loop, DeepSeek V3.1 | 3.92 | 2.29 | 48.0 | 0.85 | 0.23 | 11.9 | 37.0 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, DeepSeek V3.1: 300 calls, 0.66M input and 0.14M output tokens per run, 0.30 USD at the prices of the manifest.
Naive loop, DeepSeek V3.1: 300 calls, 0.53M input and 0.09M output tokens per run, 0.22 USD at the prices of the manifest.

Runtime 962 s on device cuda:0.
