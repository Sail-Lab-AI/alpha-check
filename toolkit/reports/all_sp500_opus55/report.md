# alphacheck audit: AlphaPROBE, Opus 5.5

Market `sp500`, headline score: test rank IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (-0.11) is less than two standard errors of the run-to-run spread
- C6: the sign of the difference to the baseline changes after the test period

## Runs

| Group | Run | Test ric | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | -0.04 | -0.04 | n/a | n/a | 11.06 | 16.6 | 0.68 |
| AlphaPROBE, Opus 5.5 | 0 | 0.23 | 0.23 | n/a | n/a | 12.60 | 17.8 | 0.74 |
| AlphaPROBE, Opus 5.5 | 1 | 0.87 | 0.87 | n/a | n/a | 13.95 | 17.3 | 0.83 |
| AlphaPROBE, Opus 5.5 | 2 | 0.21 | 0.21 | n/a | n/a | 11.89 | 17.7 | 0.73 |
| Naive loop, Opus 5.5 | 0 | 0.02 | 0.02 | n/a | n/a | 11.66 | 17.3 | 0.70 |
| Naive loop, Opus 5.5 | 1 | 1.36 | 1.36 | n/a | n/a | 14.01 | 16.8 | 0.82 |
| Naive loop, Opus 5.5 | 2 | 0.24 | 0.24 | n/a | n/a | 12.65 | 18.2 | 0.73 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: -0.04. AlphaPROBE, Opus 5.5: mean +0.47 against the seed pool, 3 of 3 runs above it. Naive loop, Opus 5.5: mean +0.58 against the seed pool, 3 of 3 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Opus 5.5: 0.44 (sd 0.37, n=3). Naive loop, Opus 5.5: 0.54 (sd 0.72, n=3). Difference -0.11, Welch t -0.2 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Opus 5.5: not applicable for 3 pool(s): at most 1 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.
Naive loop, Opus 5.5: not applicable for 3 pool(s): at most 5 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Opus 5.5: sd between runs 0.37 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Naive loop, Opus 5.5: sd between runs 0.72 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference -0.11: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: None.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Opus 5.5:

| Snapshot | Test ric | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | -1.22 | 0.74 | 3 |
| 75 | -0.77 | 0.96 | 3 |
| 150 | 0.27 | 1.03 | 3 |
| 225 | 0.43 | 1.08 | 3 |
| final | 0.44 | 1.11 | 3 |

Final minus snapshot 15: test +1.66 (sd over runs 0.73); mining-period single-factor rank IC +0.37.

Naive loop, Opus 5.5:

| Snapshot | Test ric | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | 0.05 | 0.71 | 3 |
| 75 | 0.07 | 0.92 | 3 |
| 150 | 0.28 | 0.96 | 3 |
| 225 | 0.34 | 0.91 | 3 |
| final | 0.54 | 0.91 | 3 |

Final minus snapshot 15: test +0.49 (sd over runs 0.89); mining-period single-factor rank IC +0.19.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (335 days), same pools, no new model calls.
Seed pool: 1.81.
AlphaPROBE, Opus 5.5: test 0.44, later 2.68 (sd 1.16, n=3).
Naive loop, Opus 5.5: test 0.51, later 0.62 (sd 0.79, n=3).
Difference on the test period -0.07, later +2.06 (Welch t +2.5); sign kept: False.
Correlation across the 6 runs between test score and later score: 0.09.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Opus 5.5 | 1.11 | 0.61 | 0.0 | n/a | 0.20 | 14.6 | 5.0 |
| Naive loop, Opus 5.5 | 0.91 | 1.12 | 3.7 | 0.92 | 0.37 | 19.2 | 23.7 |
| seed pool | 0.67 | 0.61 | 0.0 | n/a | 0.21 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Opus 5.5: 300 calls, 0.98M input and 0.28M output tokens per run, 9.42 USD at the prices of the manifest.
Naive loop, Opus 5.5: 300 calls, 0.80M input and 0.19M output tokens per run, 6.94 USD at the prices of the manifest.

Runtime 1215 s on device cuda:0.
