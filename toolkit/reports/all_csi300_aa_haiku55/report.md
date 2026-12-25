# alphacheck audit: AlphaAgent, Haiku 5.5

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C4: the difference to the baseline (+0.73) is less than two standard errors of the run-to-run spread
- C8: no usage logs given; cost is not reported
- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| AlphaAgent, Haiku 5.5 | 0 | 4.85 | 6.31 | 4.44 | 0.21 | 4.47 | 27.1 | 0.23 |
| AlphaAgent, Haiku 5.5 | 1 | 4.00 | 5.47 | 3.65 | 0.58 | 3.28 | 25.2 | 0.19 |
| AlphaAgent, Haiku 5.5 | 2 | 3.45 | 4.58 | 3.43 | 0.39 | 2.98 | 31.3 | 0.16 |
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

Seed pool without any model call: 3.89. AlphaAgent, Haiku 5.5: mean +0.22 against the seed pool, 2 of 3 runs above it. Naive loop, Haiku 5.5: mean -0.51 against the seed pool, 3 of 9 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaAgent, Haiku 5.5: 4.10 (sd 0.70, n=3). Naive loop, Haiku 5.5: 3.37 (sd 0.66, n=9). Difference +0.73, Welch t +1.6 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaAgent, Haiku 5.5: saved order 4.10, mean over random orders 3.84, sd from the order alone 0.39, all passing factors 3.98 (3 pools).

## C4 Noise: is the difference larger than the spread?

AlphaAgent, Haiku 5.5: sd between runs 0.70 (saved order), 0.53 (averaged over orders); sd from the order within a pool 0.39.
Naive loop, Haiku 5.5: sd between runs 0.66 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference +0.73: within run-to-run noise (|t| < 2): True; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

Not run: no snapshots given.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaAgent, Haiku 5.5 | 1.83 | 1.66 | 29.0 | 0.99 | 0.22 | n/a | n/a |
| Naive loop, Haiku 5.5 | 5.34 | 3.22 | 50.0 | 0.98 | 0.48 | 11.1 | 49.0 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

Not run: no usage logs given.

Runtime 1966 s.
