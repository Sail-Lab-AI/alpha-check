# alphacheck audit: AlphaPROBE, Fable 5.2

Market `sp500`, headline score: test rank IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (-0.62) is less than two standard errors of the run-to-run spread
- C6: the sign of the difference to the baseline changes after the test period

## Runs

| Group | Run | Test ric | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | -0.04 | -0.04 | n/a | n/a | 11.06 | 16.6 | 0.68 |
| AlphaPROBE, Fable 5.2 | 0 | -1.28 | -1.28 | n/a | n/a | 11.16 | 18.3 | 0.69 |
| AlphaPROBE, Fable 5.2 | 1 | -0.43 | -0.43 | n/a | n/a | 10.90 | 16.6 | 0.67 |
| AlphaPROBE, Fable 5.2 | 2 | -0.80 | -0.80 | n/a | n/a | 11.77 | 18.6 | 0.68 |
| Naive loop, Fable 5.2 | 0 | -1.12 | -1.12 | n/a | n/a | 12.19 | 16.3 | 0.76 |
| Naive loop, Fable 5.2 | 1 | 0.23 | 0.23 | n/a | n/a | 13.71 | 19.7 | 0.74 |
| Naive loop, Fable 5.2 | 2 | 0.23 | 0.23 | n/a | n/a | 13.71 | 19.7 | 0.74 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: -0.04. AlphaPROBE, Fable 5.2: mean -0.80 against the seed pool, 0 of 3 runs above it. Naive loop, Fable 5.2: mean -0.18 against the seed pool, 2 of 3 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Fable 5.2: -0.84 (sd 0.42, n=3). Naive loop, Fable 5.2: -0.22 (sd 0.78, n=3). Difference -0.62, Welch t -1.2 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Fable 5.2: not applicable for 3 pool(s): at most 1 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.
Naive loop, Fable 5.2: not applicable for 3 pool(s): at most 1 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Fable 5.2: sd between runs 0.42 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Naive loop, Fable 5.2: sd between runs 0.78 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference -0.62: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: None.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Fable 5.2:

| Snapshot | Test ric | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | -0.58 | 0.70 | 3 |
| 75 | -0.86 | 0.87 | 3 |
| 150 | -0.89 | 0.99 | 3 |
| 225 | -0.97 | 1.03 | 3 |
| final | -0.84 | 1.06 | 3 |

Final minus snapshot 15: test -0.26 (sd over runs 0.75); mining-period single-factor rank IC +0.36.

Naive loop, Fable 5.2:

| Snapshot | Test ric | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | -0.07 | 0.62 | 3 |
| 75 | -0.11 | 0.66 | 3 |
| 150 | -0.22 | 0.67 | 3 |
| 225 | -0.22 | 0.74 | 3 |
| final | -0.22 | 0.79 | 3 |

Final minus snapshot 15: test -0.15 (sd over runs 0.78); mining-period single-factor rank IC +0.16.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (335 days), same pools, no new model calls.
Seed pool: 1.81.
AlphaPROBE, Fable 5.2: test -0.87, later 1.90 (sd 0.07, n=3).
Naive loop, Fable 5.2: test -0.21, later -0.25 (sd 1.82, n=3).
Difference on the test period -0.65, later +2.15 (Welch t +2.0); sign kept: False.
Correlation across the 6 runs between test score and later score: -0.84.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Fable 5.2 | 1.06 | 0.51 | 0.0 | n/a | 0.23 | 14.9 | 14.3 |
| Naive loop, Fable 5.2 | 0.79 | 0.80 | 0.0 | n/a | 0.22 | 13.6 | 18.0 |
| seed pool | 0.67 | 0.61 | 0.0 | n/a | 0.21 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Fable 5.2: 300 calls, 1.00M input and 0.67M output tokens per run, 34.70 USD at the prices of the manifest.
Naive loop, Fable 5.2: 300 calls, 0.76M input and 0.36M output tokens per run, 20.54 USD at the prices of the manifest.

Runtime 58 s on device cuda:0.
