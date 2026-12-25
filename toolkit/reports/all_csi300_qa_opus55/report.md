# alphacheck audit: QuantaAlpha, Opus 5.5

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (+0.05) is less than two standard errors of the run-to-run spread
- C4: the difference to the baseline (+0.05) is smaller than the standard deviation that the factor order alone gives one pool (0.75)
- C8: no usage logs given; cost is not reported
- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| QuantaAlpha, Opus 5.5 | 0 | 3.68 | 4.57 | n/a | n/a | 2.82 | 22.8 | 0.18 |
| QuantaAlpha, Opus 5.5 | 1 | 6.48 | 9.58 | n/a | n/a | 6.58 | 23.4 | 0.38 |
| QuantaAlpha, Opus 5.5 | 2 | 3.66 | 3.86 | 3.42 | 0.75 | 4.54 | 28.2 | 0.21 |
| Naive loop, Opus 5.5 | 0 | 3.28 | 4.61 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 1 | 4.35 | 6.02 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 2 | 4.99 | 6.42 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 3 | 4.55 | 6.42 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 4 | 4.53 | 5.71 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 5 | 5.62 | 7.73 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 6 | 5.08 | 6.52 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 7 | 4.70 | 5.99 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Opus 5.5 | 8 | 3.89 | 5.14 | n/a | n/a | n/a | n/a | n/a |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. QuantaAlpha, Opus 5.5: mean +0.72 against the seed pool, 1 of 3 runs above it. Naive loop, Opus 5.5: mean +0.67 against the seed pool, 8 of 9 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

QuantaAlpha, Opus 5.5: 4.61 (sd 1.63, n=3). Naive loop, Opus 5.5: 4.55 (sd 0.68, n=9). Difference +0.05, Welch t +0.1 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

QuantaAlpha, Opus 5.5: saved order 3.66, mean over random orders 3.42, sd from the order alone 0.75, all passing factors 3.70 (1 pools).
QuantaAlpha, Opus 5.5: not applicable for 2 pool(s): at most 12 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.

## C4 Noise: is the difference larger than the spread?

QuantaAlpha, Opus 5.5: sd between runs 1.63 (saved order), n/a (averaged over orders); sd from the order within a pool 0.75.
Naive loop, Opus 5.5: sd between runs 0.68 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference +0.05: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: True.

## C5 Course of the search: what do later calls add?

Not run: no snapshots given.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| QuantaAlpha, Opus 5.5 | 1.70 | 2.93 | 14.3 | 0.85 | 0.15 | n/a | n/a |
| Naive loop, Opus 5.5 | 5.88 | 4.80 | 49.8 | 0.99 | 0.52 | 20.2 | 49.6 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

Not run: no usage logs given.

Runtime 522 s.
