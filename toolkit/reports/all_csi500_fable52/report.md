# alphacheck audit: AlphaPROBE, Fable 5.2

Market `csi500`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (-0.83) is less than two standard errors of the run-to-run spread
- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 5.18 | 8.45 | 5.14 | 0.05 | 7.49 | 26.5 | 0.37 |
| AlphaPROBE, Fable 5.2 | 0 | 4.15 | 5.58 | 4.88 | 0.66 | 4.63 | 31.9 | 0.22 |
| AlphaPROBE, Fable 5.2 | 1 | 6.24 | 7.89 | 5.07 | 0.67 | 8.72 | 29.3 | 0.40 |
| AlphaPROBE, Fable 5.2 | 2 | 4.37 | 7.03 | 4.98 | 0.50 | 6.75 | 30.5 | 0.31 |
| Naive loop, Fable 5.2 | 0 | 5.55 | 8.13 | 5.06 | 0.53 | 6.40 | 29.5 | 0.31 |
| Naive loop, Fable 5.2 | 1 | 6.08 | 9.49 | 5.18 | 0.70 | 8.78 | 23.3 | 0.45 |
| Naive loop, Fable 5.2 | 2 | 6.13 | 8.40 | 5.13 | 0.74 | 6.95 | 29.7 | 0.34 |
| Naive loop, Fable 5.2 | 3 | 5.60 | 8.77 | 5.31 | 0.65 | 8.36 | 26.9 | 0.41 |
| Naive loop, Fable 5.2 | 4 | 5.38 | 8.08 | 5.53 | 0.67 | 6.20 | 25.2 | 0.31 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 5.18. AlphaPROBE, Fable 5.2: mean -0.26 against the seed pool, 1 of 3 runs above it. Naive loop, Fable 5.2: mean +0.57 against the seed pool, 5 of 5 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Fable 5.2: 4.92 (sd 1.15, n=3). Naive loop, Fable 5.2: 5.74 (sd 0.34, n=5). Difference -0.83, Welch t -1.2 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Fable 5.2: saved order 4.92, mean over random orders 4.98, sd from the order alone 0.61, all passing factors 4.85 (3 pools).
Naive loop, Fable 5.2: saved order 5.74, mean over random orders 5.24, sd from the order alone 0.66, all passing factors 5.37 (5 pools).
Difference on the shuffled score: -0.26, Welch t -2.7.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Fable 5.2: sd between runs 1.15 (saved order), 0.09 (averaged over orders); sd from the order within a pool 0.61.
Naive loop, Fable 5.2: sd between runs 0.34 (saved order), 0.18 (averaged over orders); sd from the order within a pool 0.66.
Difference -0.83: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Fable 5.2:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 4.89 | 2.73 | 3 |
| 75 | 5.15 | 3.41 | 3 |
| 150 | 5.00 | 3.53 | 3 |
| 225 | 4.96 | 3.71 | 3 |
| final | 4.92 | 3.98 | 3 |

Final minus snapshot 15: test +0.03 (sd over runs 1.09); mining-period single-factor rank IC +1.26.

Naive loop, Fable 5.2:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.05 | 2.89 | 5 |
| 75 | 5.87 | 3.67 | 5 |
| 150 | 6.04 | 4.08 | 5 |
| 225 | 5.86 | 4.12 | 5 |
| final | 5.74 | 4.26 | 5 |

Final minus snapshot 15: test +0.70 (sd over runs 0.24); mining-period single-factor rank IC +1.37.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Fable 5.2 | 3.98 | 4.05 | 47.0 | 0.91 | 0.23 | 15.1 | 16.3 |
| Naive loop, Fable 5.2 | 4.26 | 5.48 | 48.0 | 0.98 | 0.28 | 13.2 | 21.4 |
| seed pool | 2.29 | 2.98 | 15.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Fable 5.2: 300 calls, 0.99M input and 0.68M output tokens per run, 35.28 USD at the prices of the manifest.
Naive loop, Fable 5.2: 300 calls, 0.73M input and 0.39M output tokens per run, 21.38 USD at the prices of the manifest.

Runtime 720 s.
