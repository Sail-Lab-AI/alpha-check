# CSI300 comparison, state of 2026-12-18 22:00 UTC

Test period 2022-07..2025-06, label 20-day return, common evaluator (eval/evaluate_pool.py, eval/evaluate_values.py),
paper-rule backtest (eval/paper_backtest.py, net of 0.1% round trip). IC values x100. "±" = sd across runs.
"Shuffled IC" = mean test IC over 20 random factor orders of the same pool (analysis/order_sensitivity_v2.json);
"within-pool sd" = sd over those 20 orders, averaged over runs. "All factors" = combination uses every passing factor.

| Method | Model | n | Test IC (saved order) | per run | RankIC | Net AR % | per run | MDD % | SR | Shuffled IC | within-pool sd | All factors IC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Seed pool, 0 calls | - | 1 | 3.89 | | 5.74 | 3.24 | | 25.9 | 0.19 | 3.89 | 0.00 | 3.89 |
| AlphaPROBE | DeepSeek V3.1 | 3 | 5.00±0.48 | 4.45 5.25 5.31 | 6.48 | 4.20±0.55 | 3.60 4.30 4.69 | 28.7 | 0.23 | 4.91±0.24 | 0.65 | 5.09±0.55 |
| AlphaPROBE | Haiku 5.5 | 5 | 4.60±1.07 | 5.94 5.37 4.22 3.19 4.30 | 5.44 | 3.19±1.89 | 5.75 3.72 2.76 3.22 0.49 | 28.0 | 0.18 | 4.67±0.63 | 0.77 | 4.87±1.16 |
| AlphaPROBE | Fable 5.2 | 5 | 4.85±0.71 | 4.89 4.26 4.13 5.90 5.06 | 6.36 | 4.67±1.65 | 4.56 4.43 3.73 7.44 3.18 | 22.6 | 0.27 | 4.92±0.49 | 0.65 | 5.14±0.37 |
| AlphaPROBE | Opus 5.5 | 5 | 3.74±1.10 | 3.48 3.59 3.84 5.41 2.36 | 4.55 | 1.63±2.17 | 1.55 1.00 1.15 5.18 -0.73 | 25.9 | 0.10 | 3.93±0.58 | 0.67 | 4.62±0.81 |
| Naive loop | Haiku 5.5 | 5 | 3.38±0.64 | 3.92 2.66 2.79 4.05 3.48 | 4.70 | 1.74±0.89 | 2.82 1.88 1.05 2.32 0.64 | 32.2 | 0.10 | 3.49±0.28 | 0.51 | 4.10±0.30 |
| Naive loop | Fable 5.2 | 5 | 6.48±1.13 | 5.92 7.27 7.28 4.75 7.19 | 8.56 | 7.23±3.29 | 5.04 8.92 10.80 2.68 8.70 | 21.9 | 0.44 | 5.70±0.45 | 0.78 | 6.39±1.37 |
| Naive loop | Opus 5.5 | 5 | 4.34±0.64 | 3.27 4.35 4.99 4.54 4.53 | 5.84 | 2.39±1.52 | 2.68 4.65 2.52 1.54 0.57 | 28.2 | 0.13 | 4.60±0.25 | 0.57 | 4.71±0.49 |
| QuantaAlpha (h20, <=2020) | Haiku 5.5 | 1 | 4.07 | | 4.58 | 0.53 | | 26.2 | 0.03 | n/a | n/a | n/a |
| QuantaAlpha (h20, <=2020) | Fable 5.2 | 1 | 6.28 | | 8.31 | 5.73 | | 14.6 | 0.40 | n/a | n/a | n/a |
| QuantaAlpha (h20, <=2020) | Opus 5.5 | 1 | 3.68 | | 4.57 | 2.82 | | 22.8 | 0.18 | n/a | n/a | n/a |

Reference: all CSI300 members equal weight, gross AR 0.56%. AlphaPROBE paper: AR 7.50%, MDD 22.25%, SR 0.44.

Budgets (not equalized). AlphaPROBE and naive loop: 300 calls per run. QuantaAlpha (calls / input tokens / output tokens):
Haiku 164 / 0.77M / 0.20M (25 factors); Fable 110 / 0.49M / 0.16M (33); Opus 115 / 0.52M / 0.11M (33).

QuantaAlpha deviations from its defaults: label 20-day instead of next-day; data and in-loop backtest limited to 2010-2020;
user-guide settings (2 directions, 3 loops, 5 rounds, 3 factors per hypothesis); official `$return` computation kept.
Shuffle analysis not available for QuantaAlpha (factors saved as values, not expressions in the AlphaPROBE grammar).

Shuffled IC per run (AlphaPROBE vs naive loop, 5 runs each):
- Haiku: AlphaPROBE 5.06 5.60 4.22 4.27 4.19 | naive 3.41 3.03 3.72 3.71 3.57 (AlphaPROBE higher by 1.18)
- Fable: AlphaPROBE 5.27 5.25 4.35 5.32 4.41 | naive 5.90 5.88 6.23 5.15 5.32 (naive higher by 0.78)
- Opus:  AlphaPROBE 4.15 3.67 3.30 4.82 3.69 | naive 4.49 4.32 4.73 4.96 4.50 (naive higher by 0.67)
Rough Welch t on these (n=5 vs 5, no multiple-comparison correction): t about 3.8, 2.6, 2.4.
