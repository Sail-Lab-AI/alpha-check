# alphacheck audit: AlphaPROBE, Haiku 5.5

Market `csi500`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 5.18 | 8.45 | 5.14 | 0.05 | 7.49 | 26.5 | 0.37 |
| AlphaPROBE, Haiku 5.5 | 0 | 5.92 | 7.83 | 5.08 | 0.52 | 7.66 | 30.3 | 0.37 |
| AlphaPROBE, Haiku 5.5 | 1 | 5.53 | 7.32 | 5.41 | 0.51 | 7.44 | 29.6 | 0.35 |
| AlphaPROBE, Haiku 5.5 | 2 | 4.95 | 7.47 | 4.98 | 0.40 | 6.01 | 29.9 | 0.29 |
| Naive loop, Haiku 5.5 | 0 | 3.85 | 6.53 | 3.62 | 0.80 | 4.86 | 27.6 | 0.24 |
| Naive loop, Haiku 5.5 | 1 | 4.84 | 6.98 | 4.82 | 0.70 | 7.62 | 29.7 | 0.36 |
| Naive loop, Haiku 5.5 | 2 | 5.36 | 8.54 | 5.34 | 0.54 | 7.25 | 30.3 | 0.35 |
| Naive loop, Haiku 5.5 | 3 | 4.37 | 7.04 | 4.22 | 0.37 | 4.23 | 32.6 | 0.20 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 5.18. AlphaPROBE, Haiku 5.5: mean +0.29 against the seed pool, 2 of 3 runs above it. Naive loop, Haiku 5.5: mean -0.57 against the seed pool, 1 of 4 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Haiku 5.5: 5.47 (sd 0.49, n=3). Naive loop, Haiku 5.5: 4.60 (sd 0.64, n=4). Difference +0.86, Welch t +2.0 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Haiku 5.5: saved order 5.47, mean over random orders 5.16, sd from the order alone 0.48, all passing factors 4.41 (3 pools).
Naive loop, Haiku 5.5: saved order 4.60, mean over random orders 4.50, sd from the order alone 0.60, all passing factors 4.70 (4 pools).
Difference on the shuffled score: +0.66, Welch t +1.7.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Haiku 5.5: sd between runs 0.49 (saved order), 0.23 (averaged over orders); sd from the order within a pool 0.48.
Naive loop, Haiku 5.5: sd between runs 0.64 (saved order), 0.74 (averaged over orders); sd from the order within a pool 0.60.
Difference +0.86: within run-to-run noise (|t| < 2): False; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Haiku 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.50 | 2.89 | 3 |
| 75 | 5.86 | 4.09 | 3 |
| 150 | 5.98 | 4.50 | 3 |
| 225 | 5.59 | 4.96 | 3 |
| final | 5.47 | 5.16 | 3 |

Final minus snapshot 15: test -0.04 (sd over runs 1.26); mining-period single-factor rank IC +2.27.

Naive loop, Haiku 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.15 | 3.17 | 4 |
| 75 | 4.80 | 4.37 | 4 |
| 150 | 5.19 | 4.95 | 4 |
| 225 | 4.62 | 5.13 | 4 |
| final | 4.60 | 5.34 | 4 |

Final minus snapshot 15: test -0.54 (sd over runs 0.63); mining-period single-factor rank IC +2.17.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Haiku 5.5 | 5.16 | 5.47 | 49.7 | 0.99 | 0.29 | 11.8 | 23.3 |
| Naive loop, Haiku 5.5 | 5.34 | 4.57 | 50.0 | 1.00 | 0.39 | 9.8 | 38.8 |
| seed pool | 2.29 | 2.98 | 15.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Haiku 5.5: 300 calls, 0.96M input and 0.63M output tokens per run, 0.41 USD at the prices of the manifest.
Naive loop, Haiku 5.5: 300 calls, 0.71M input and 0.36M output tokens per run, 0.25 USD at the prices of the manifest.

Runtime 218 s.
