# alphacheck audit: Alpha158

Market `csi300`, headline score: test IC x 100 of the combined signal (20-day label unless changed). Test period 2022-07-01 to 2025-06-30.

## Warnings

- C2: no baseline runs given; the method is not compared with a matched baseline
- C8: no usage logs given; cost is not reported

## Runs

| Group | Run | Test ic | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |
|---|---|---|---|---|---|---|---|---|
| seed pool | - | 3.89 | 5.74 | n/a | n/a | 3.24 | 25.9 | 0.19 |
| Alpha158 | 0 | 1.56 | 1.16 | 3.78 | 0.77 | 0.52 | 37.0 | 0.02 |

## C1 Seed reference: does the search beat its starting pool?

Seed pool without any model call: 3.89. Alpha158: mean -2.32 against the seed pool, 0 of 1 runs above it.

## C2 Matched baseline: is the gain from the method or from the model?

Not run: no baseline.

## C3 Order sensitivity: does the score depend on the order of the pool file?

Alpha158: saved order 1.56, mean over random orders 3.78, sd from the order alone 0.77, all passing factors 4.65 (1 pools).

## C4 Noise: is the difference larger than the spread?

Alpha158: sd between runs n/a (saved order), n/a (averaged over orders); sd from the order within a pool 0.77.

## C5 Course of the search: what do later calls add?

Not run: no snapshots given.

## C6 Later period: does the order of the test period last?

Window 2025-07-01 to 2026-10-28 (322 days), same pools, no new model calls.
Seed pool: -1.46.
Alpha158: test 1.65, later -5.78 (sd n/a, n=1).

## C7 Factor level: do the single factors hold up after the mining period?

| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |
|---|---|---|---|---|---|---|---|
| Alpha158 | 1.63 | 2.38 | 27.0 | 0.93 | 0.29 | n/a | n/a |
| seed pool | 1.37 | 3.30 | 5.0 | 1.00 | 0.23 | 13.4 | 8.0 |

## C8 Cost

Not run: no usage logs given.

Runtime 3907 s on device cuda:0.
