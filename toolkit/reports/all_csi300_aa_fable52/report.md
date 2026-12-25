# alphacheck audit: AlphaAgent, Fable 5.2

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C8: no usage logs given; cost is not reported
- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| AlphaAgent, Fable 5.2 | 0 | 3.86 | 5.13 | 4.15 | 0.24 | 3.12 | 30.9 | 0.17 |
| AlphaAgent, Fable 5.2 | 1 | 3.46 | 4.58 | 3.32 | 0.19 | 2.15 | 31.1 | 0.12 |
| AlphaAgent, Fable 5.2 | 2 | 3.39 | 4.44 | 3.76 | 0.37 | 1.82 | 29.1 | 0.10 |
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

Seed pool without any model call: 3.89. AlphaAgent, Fable 5.2: mean -0.31 against the seed pool, 0 of 3 runs above it. Naive loop, Fable 5.2: mean +1.94 against the seed pool, 10 of 10 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaAgent, Fable 5.2: 3.57 (sd 0.25, n=3). Naive loop, Fable 5.2: 5.83 (sd 1.09, n=10). Difference -2.26, Welch t -6.0 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaAgent, Fable 5.2: saved order 3.57, mean over random orders 3.74, sd from the order alone 0.27, all passing factors 3.81 (3 pools).

## C4 Noise: is the difference larger than the spread?

AlphaAgent, Fable 5.2: sd between runs 0.25 (saved order), 0.41 (averaged over orders); sd from the order within a pool 0.27.
Naive loop, Fable 5.2: sd between runs 1.09 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference -2.26: within run-to-run noise (|t| < 2): False; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

Not run: no snapshots given.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaAgent, Fable 5.2 | 2.10 | 2.45 | 39.7 | 0.92 | 0.24 | n/a | n/a |
| Naive loop, Fable 5.2 | 2.76 | 4.80 | 33.6 | 0.96 | 0.23 | 13.9 | 20.4 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

Not run: no usage logs given.

Runtime 2512 s.
