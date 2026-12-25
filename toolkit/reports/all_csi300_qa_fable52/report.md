# alphacheck audit: QuantaAlpha, Fable 5.2

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (-1.00) is less than two standard errors of the run-to-run spread
- C8: no usage logs given; cost is not reported
- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| QuantaAlpha, Fable 5.2 | 0 | 6.28 | 8.31 | 6.21 | 0.10 | 5.73 | 14.6 | 0.40 |
| QuantaAlpha, Fable 5.2 | 1 | 4.56 | 6.16 | n/a | n/a | 1.94 | 25.0 | 0.12 |
| QuantaAlpha, Fable 5.2 | 2 | 3.66 | 4.34 | n/a | n/a | 3.41 | 23.9 | 0.20 |
| Naive loop, Fable 5.2 | 0 | 5.92 | 7.90 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 1 | 7.27 | 10.05 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 2 | 7.28 | 9.06 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 3 | 4.74 | 6.69 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 4 | 7.19 | 9.11 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 5 | 5.60 | 6.82 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 6 | 4.29 | 5.27 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 7 | 5.65 | 7.20 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 8 | 4.98 | 6.58 | n/a | n/a | n/a | n/a | n/a |
| Naive loop, Fable 5.2 | 9 | 5.36 | 7.70 | n/a | n/a | n/a | n/a | n/a |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. QuantaAlpha, Fable 5.2: mean +0.95 against the seed pool, 2 of 3 runs above it. Naive loop, Fable 5.2: mean +1.94 against the seed pool, 10 of 10 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

QuantaAlpha, Fable 5.2: 4.83 (sd 1.33, n=3). Naive loop, Fable 5.2: 5.83 (sd 1.09, n=10). Difference -1.00, Welch t -1.2 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

QuantaAlpha, Fable 5.2: saved order 6.28, mean over random orders 6.21, sd from the order alone 0.10, all passing factors 6.23 (1 pools).
QuantaAlpha, Fable 5.2: not applicable for 2 pool(s): at most 5 factors pass the thresholds on a test day, not more than the 15 that are used, so the order cannot change the selection.

## C4 Noise: is the difference larger than the spread?

QuantaAlpha, Fable 5.2: sd between runs 1.33 (saved order), n/a (averaged over orders); sd from the order within a pool 0.10.
Naive loop, Fable 5.2: sd between runs 1.09 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference -1.00: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

Not run: no snapshots given.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| QuantaAlpha, Fable 5.2 | 1.82 | 2.79 | 12.0 | 0.81 | 0.18 | n/a | n/a |
| Naive loop, Fable 5.2 | 2.76 | 4.80 | 33.6 | 0.96 | 0.23 | 13.9 | 20.4 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

Not run: no usage logs given.

Runtime 576 s.
