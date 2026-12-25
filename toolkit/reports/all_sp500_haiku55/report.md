# alphacheck audit: AlphaPROBE, Haiku 5.5

Market `sp500`, headline score: test rank IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (+0.18) is less than two standard errors of the run-to-run spread

## Runs

| Group | Run | Test ric | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | -0.04 | -0.04 | n/a | n/a | 11.06 | 16.6 | 0.68 |
| AlphaPROBE, Haiku 5.5 | 0 | -0.84 | -0.84 | n/a | n/a | 10.96 | 18.3 | 0.66 |
| AlphaPROBE, Haiku 5.5 | 1 | 0.05 | 0.05 | n/a | n/a | 13.21 | 17.8 | 0.78 |
| AlphaPROBE, Haiku 5.5 | 2 | 0.53 | 0.53 | n/a | n/a | 13.30 | 18.1 | 0.78 |
| Naive loop, Haiku 5.5 | 0 | -0.40 | -0.40 | n/a | n/a | 10.95 | 16.9 | 0.68 |
| Naive loop, Haiku 5.5 | 1 | -0.17 | -0.17 | n/a | n/a | 11.23 | 17.1 | 0.69 |
| Naive loop, Haiku 5.5 | 2 | -0.21 | -0.21 | n/a | n/a | 11.09 | 17.3 | 0.68 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: -0.04. AlphaPROBE, Haiku 5.5: mean -0.04 against the seed pool, 2 of 3 runs above it. Naive loop, Haiku 5.5: mean -0.22 against the seed pool, 0 of 3 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaPROBE, Haiku 5.5: -0.08 (sd 0.69, n=3). Naive loop, Haiku 5.5: -0.26 (sd 0.13, n=3). Difference +0.18, Welch t +0.4 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaPROBE, Haiku 5.5: not applicable for 3 pool(s): at most 1 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.
Naive loop, Haiku 5.5: not applicable for 3 pool(s): at most 1 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.

## C4 Noise: is the difference larger than the spread?

AlphaPROBE, Haiku 5.5: sd between runs 0.69 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Naive loop, Haiku 5.5: sd between runs 0.13 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference +0.18: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: None.

## C5 Course of the search: what do later calls add?

AlphaPROBE, Haiku 5.5:

| Snapshot | Test ric | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | -0.93 | 0.72 | 3 |
| 75 | 0.12 | 0.97 | 3 |
| 150 | 0.29 | 1.04 | 3 |
| 225 | -0.12 | 1.09 | 3 |
| final | -0.08 | 1.12 | 3 |

Final minus snapshot 15: test +0.85 (sd over runs 0.82); mining-period single-factor rank IC +0.40.

Naive loop, Haiku 5.5:

| Snapshot | Test ric | Single-factor abs. rank IC, mining period | Runs |
|---|---|---|---|
| 15 | -0.76 | 0.76 | 3 |
| 75 | -0.15 | 1.01 | 3 |
| 150 | -0.15 | 1.07 | 3 |
| 225 | -0.17 | 1.10 | 3 |
| final | -0.26 | 1.10 | 3 |

Final minus snapshot 15: test +0.50 (sd over runs 0.43); mining-period single-factor rank IC +0.35.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (335 days), same pools, no new model calls.
Seed pool: 1.81.
AlphaPROBE, Haiku 5.5: test -0.06, later 1.79 (sd 1.20, n=3).
Naive loop, Haiku 5.5: test -0.28, later -0.86 (sd 1.59, n=3).
Difference on the test period +0.22, later +2.66 (Welch t +2.3); sign kept: True.
Correlation across the 6 runs between test score and later score: -0.10.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaPROBE, Haiku 5.5 | 1.12 | 0.68 | 0.3 | 0.00 | 0.20 | 11.6 | 5.7 |
| Naive loop, Haiku 5.5 | 1.10 | 0.80 | 3.3 | 0.24 | 0.22 | 12.1 | 8.7 |
| seed pool | 0.67 | 0.61 | 0.0 | n/a | 0.21 | 13.4 | 8.0 |

## C8 Cost

AlphaPROBE, Haiku 5.5: 300 calls, 0.98M input and 0.63M output tokens per run, 0.41 USD at the prices of the manifest.
Naive loop, Haiku 5.5: 300 calls, 0.75M input and 0.42M output tokens per run, 0.28 USD at the prices of the manifest.

Runtime 57 s on device cuda:0.
