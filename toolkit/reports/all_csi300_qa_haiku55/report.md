# alphacheck audit: QuantaAlpha, Haiku 5.5

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (+0.14) is less than two standard errors of the run-to-run spread
- C8: no usage logs given; cost is not reported
- C6: no later_end given; nothing is evaluated after the test period
- the prediction is nearly constant on some days, where the official Pearson IC is a covariance: use metric: ric

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| QuantaAlpha, Haiku 5.5 | 0 | 4.10 | 4.57 | n/a | n/a | 0.28 | 26.6 | 0.02 |
| QuantaAlpha, Haiku 5.5 | 1 | 4.25 | 4.11 | n/a | n/a | 3.92 | 34.4 | 0.17 |
| QuantaAlpha, Haiku 5.5 | 2 | 2.20 | 3.37 | n/a | n/a | 3.28 | 25.1 | 0.16 |
| Naive loop, Haiku 5.5 | 0 | 3.92 | 5.66 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 1 | 2.66 | 3.50 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 2 | 2.79 | 3.89 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 3 | 4.05 | 5.51 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 4 | 3.48 | 4.95 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 5 | 4.07 | 5.73 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 6 | 3.72 | 4.66 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 7 | 2.27 | 3.63 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Haiku 5.5 | 8 | 3.39 | 4.11 | n/a | n/a | n/a | n/a | n/a |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. QuantaAlpha, Haiku 5.5: mean -0.37 against the seed pool, 2 of 3 runs above it. Naive loop, Haiku 5.5: mean -0.51 against the seed pool, 3 of 9 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

QuantaAlpha, Haiku 5.5: 3.52 (sd 1.14, n=3). Naive loop, Haiku 5.5: 3.37 (sd 0.66, n=9). Difference +0.14, Welch t +0.2 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

QuantaAlpha, Haiku 5.5: not applicable for 3 pool(s): at most 10 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.

## C4 Noise: is the difference larger than the spread?

QuantaAlpha, Haiku 5.5: sd between runs 1.14 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Naive loop, Haiku 5.5: sd between runs 0.66 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference +0.14: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: None.

## C5 Course of the search: what do later calls add?

Not run: no snapshots given.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| QuantaAlpha, Haiku 5.5 | 1.49 | 1.57 | 8.3 | 0.97 | 0.24 | n/a | n/a |
| Naive loop, Haiku 5.5 | 5.34 | 3.22 | 50.0 | 0.98 | 0.48 | 11.1 | 49.0 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

Not run: no usage logs given.

Runtime 354 s.
