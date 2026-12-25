# alphacheck audit: AlphaAgent, Opus 5.5

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C8: no usage logs given; cost is not reported
- C6: no later_end given; nothing is evaluated after the test period

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| AlphaAgent, Opus 5.5 | 0 | 3.39 | 4.69 | 3.57 | 0.22 | 2.65 | 26.1 | 0.15 |
| AlphaAgent, Opus 5.5 | 1 | 3.55 | 4.20 | 3.69 | 0.43 | 2.16 | 28.7 | 0.12 |
| AlphaAgent, Opus 5.5 | 2 | 4.06 | 5.07 | 3.36 | 0.46 | 3.69 | 25.5 | 0.21 |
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

Seed pool without any model call: 3.89. AlphaAgent, Opus 5.5: mean -0.22 against the seed pool, 1 of 3 runs above it. Naive loop, Opus 5.5: mean +0.67 against the seed pool, 8 of 9 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

AlphaAgent, Opus 5.5: 3.67 (sd 0.35, n=3). Naive loop, Opus 5.5: 4.55 (sd 0.68, n=9). Difference -0.89, Welch t -2.9 (uncorrected).

## C3 Order sensitivity: does the score depend on the order of the pool file?

AlphaAgent, Opus 5.5: saved order 3.67, mean over random orders 3.54, sd from the order alone 0.37, all passing factors 3.87 (3 pools).

## C4 Noise: is the difference larger than the spread?

AlphaAgent, Opus 5.5: sd between runs 0.35 (saved order), 0.17 (averaged over orders); sd from the order within a pool 0.37.
Naive loop, Opus 5.5: sd between runs 0.68 (saved order), n/a (averaged over orders); sd from the order within a pool n/a.
Difference -0.89: within run-to-run noise (|t| < 2): False; smaller than the order sd of one pool: False.

## C5 Course of the search: what do later calls add?

Not run: no snapshots given.

## C6 Later period: does the order of the test period last?

Not run: no later_end given.

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| AlphaAgent, Opus 5.5 | 1.89 | 2.11 | 37.7 | 0.93 | 0.20 | n/a | n/a |
| Naive loop, Opus 5.5 | 5.88 | 4.80 | 49.8 | 0.99 | 0.52 | 20.2 | 49.6 |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

Not run: no usage logs given.

Runtime 2272 s.
