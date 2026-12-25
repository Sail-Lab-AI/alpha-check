# Paper-rule backtest, CSI300 test period 2022-07-01 to 2025-06-30

Rule (AlphaPROBE Appendix A.1.3): buy the top 20% each trading day, sell after 20 days, long only, 0.1% round-trip cost.
Script and its assumptions: `eval/paper_backtest.py`. Pools are evaluated in saved file order (see the order-sensitivity note in `analysis/`).
Reference, all index members equal-weighted under the same holding rule, no cost: AR 0.56%.

| run | test IC | AR net | MDD | SR | AR before cost |
|---|---|---|---|---|---|
| paper (DeepSeek V3.1) | 5.84 | 7.50% | 22.25% | 0.441 | |
| csi300_deepseek31_paper_emb4b_r0 | 4.45 | 3.60% | 28.97% | 0.200 | 4.89% |
| csi300_deepseek31_paper_emb4b_r1 | 5.25 | 4.30% | 27.13% | 0.249 | 5.59% |
| csi300_deepseek31_paper_emb4b_r2 | 5.31 | 4.69% | 29.92% | 0.253 | 5.97% |
| csi300_fable52_paper_emb4b_r0 | 4.89 | 4.56% | 22.58% | 0.260 | 5.84% |
| csi300_fable52_paper_emb4b_r1 | 4.26 | 4.43% | 25.70% | 0.249 | 5.72% |
| csi300_fable52_paper_emb4b_r2 | 4.13 | 3.73% | 22.96% | 0.212 | 5.02% |
| csi300_fable52_paper_r0 | 4.73 | 4.40% | 24.83% | 0.245 | 5.69% |
| csi300_haiku55_paper_emb4b_r0 | 5.94 | 5.75% | 29.80% | 0.307 | 7.04% |
| csi300_haiku55_paper_emb4b_r1 | 5.37 | 3.72% | 27.18% | 0.215 | 5.01% |
| csi300_haiku55_paper_emb4b_r2 | 4.22 | 2.76% | 24.66% | 0.166 | 4.05% |
| csi300_opus55_paper_emb4b_r0 | 3.48 | 1.55% | 28.39% | 0.090 | 2.84% |
| csi300_opus55_paper_emb4b_r1 | 3.59 | 1.00% | 23.08% | 0.064 | 2.29% |
| csi300_opus55_paper_emb4b_r2 | 3.84 | 1.15% | 23.85% | 0.068 | 2.44% |
| csi300_opus55_paper_r0 | 5.53 | 6.15% | 20.68% | 0.362 | 7.44% |
| csi300_opus55_paper_r1 | 4.33 | 1.49% | 27.64% | 0.086 | 2.78% |
| csi300_opus55_paper_r2 | 4.46 | 4.66% | 23.86% | 0.278 | 5.95% |
