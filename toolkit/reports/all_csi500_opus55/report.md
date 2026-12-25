# alphacheck audit: AlphaPROBE, Opus 5.5

Market `csi500`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (+0.77) is less than two standard errors of the run-to-run spread
- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 5.18 | 8.45 | 5.14 | 0.05 | 7.49 | 26.5 | 0.37 |
| AlphaPROBE, Opus 5.5 | 0 | 5.73 | 7.79 | 5.09 | 0.79 | 10.13 | 30.4 | 0.46 |
| AlphaPROBE, Opus 5.5 | 1 | 5.19 | 6.72 | 4.68 | 0.73 | 7.13 | 28.6 | 0.34 |
| AlphaPROBE, Opus 5.5 | 2 | 5.13 | 7.59 | 5.41 | 0.69 | 8.48 | 30.0 | 0.39 |
| Naive loop, Opus 5.5 | 0 | 3.36 | 6.65 | 4.55 | 0.56 | 2.97 | 29.9 | 0.15 |
| Naive loop, Opus 5.5 | 1 | 4.47 | 8.14 | 4.31 | 0.27 | 5.55 | 29.6 | 0.27 |
| Naive loop, Opus 5.5 | 2 | 4.30 | 7.25 | 3.94 | 0.33 | 4.84 | 29.2 | 0.24 |
| Naive loop, Opus 5.5 | 3 | 6.18 | 9.37 | 5.83 | 0.42 | 7.70 | 23.4 | 0.42 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 5.18. AlphaPROBE, Opus 5.5: mean +0.17 against the seed pool, 2 of 3 runs above it. Naive loop, Opus 5.5: mean -0.60 against the seed pool, 1 of 4 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Opus 5.5: 5.35 (sd 0.33, n=3). Naive loop, Opus 5.5: 4.58 (sd 1.17, n=4). Difference +0.77, Welch t +1.2 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Opus 5.5: saved order 5.35, mean over random orders 5.06, sd from the order alone 0.74, all passing factors 5.51 (3 pools).
Naive loop, Opus 5.5: saved order 4.58, mean over random orders 4.66, sd from the order alone 0.40, all passing factors 5.00 (4 pools).
Difference on the shuffled score: +0.40, Welch t +0.9.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Opus 5.5: sd between runs 0.33 (saved order), 0.36 (averaged over orders); sd from the order within a pool 0.74.
Naive loop, Opus 5.5: sd between runs 1.17 (saved order), 0.82 (averaged over orders); sd from the order within a pool 0.40.
Difference +0.77: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Opus 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.49 | 2.81 | 3 |
| 75 | 4.97 | 3.49 | 3 |
| 150 | 4.98 | 3.87 | 3 |
| 225 | 5.22 | 4.00 | 3 |
| final | 5.35 | 4.25 | 3 |

Final minus snapshot 15: test -0.14 (sd over runs 0.28); mining-period single-factor rank IC +1.44.

Naive loop, Opus 5.5:

| Snapshot | Test ic | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 5.46 | 3.36 | 4 |
| 75 | 4.77 | 5.67 | 4 |
| 150 | 4.49 | 6.34 | 4 |
| 225 | 4.50 | 6.45 | 4 |
| final | 4.58 | 6.51 | 4 |

Final minus snapshot 15: test -0.88 (sd over runs 0.51); mining-period single-factor rank IC +3.15.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Opus 5.5 | 4.25 | 4.46 | 49.0 | 0.90 | 0.23 | 14.9 | 17.0 |
| Naive loop, Opus 5.5 | 6.51 | 6.39 | 50.0 | 0.99 | 0.55 | 19.1 | 47.2 |
| seed pool | 2.29 | 2.98 | 15.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Opus 5.5: 300 calls, 0.97M input and 0.28M output tokens per run, 9.46 USD at the prices of the manifest.
Naive loop, Opus 5.5: 300 calls, 0.81M input and 0.19M output tokens per run, 7.06 USD at the prices of the manifest.

Runtime 218 s.
