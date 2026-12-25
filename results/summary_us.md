# S&P 500, AlphaPROBE paper setting, Qwen3-Embedding-4B, one run per model (2026-12-18)

Mining 2010-2020, validation 2021-01 to 2022-06, test 2022-07 to 2025-06. The AlphaPROBE paper reports no US numbers.
Data limits: Yahoo prices (most delisted tickers missing, so returns are too good), `$vwap` is (high+low+close)/3.

| run | test RankIC | test IC, predictions clipped at 3 sd | validation RankIC | net AR | MDD | SR |
|---|---|---|---|---|---|---|
| sp500_haiku55_paper_emb4b_r0 | -0.84 | -1.04 | -4.92 | 10.96% | 18.31% | 0.66 |
| sp500_fable52_paper_emb4b_r0 | -1.28 | -1.14 | -6.53 | 11.16% | 18.30% | 0.69 |
| sp500_opus55_paper_emb4b_r0 | 0.23 | 0.60 | -2.99 | 12.60% | 17.76% | 0.74 |
| all index members, equal weight, no cost | | | | 14.17% | 17.71% | 0.85 |

The plain Pearson IC written in `*.fast_eval.json` (-0.21, -0.09, 0.00) is not usable for these runs: the combined
prediction is almost constant across stocks with a few extreme values per day (largest within-day z-score 4 to 9 at the
median, up to 22), and for the Opus run the float32 Pearson is exactly 0 on every day. Use RankIC here.
Backtest rule and assumptions: `eval/paper_backtest.py`.
