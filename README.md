# AlphaCheck

> “We want to make the evaluation of alpha mining fairer.” — [Sail Lab](https://sail-lab.ai)

Code and data for the paper **"AlphaCheck: What Standard Evaluations Miss in LLM-Based Alpha Mining"**.

The paper re-evaluates three LLM-based alpha-mining frameworks (AlphaPROBE, QuantaAlpha, AlphaAgent) against a
naive loop that calls the same model with the same budget, and turns each finding into a check. `alphacheck` is
the toolkit that runs these checks on the factor pools of any method. It makes no model calls.

## What is here

| Folder | Content |
|---|---|
| `toolkit/` | The `alphacheck` package, its README, the manifests of the 16 configurations of the paper (`examples/`) and the audit report of each (`reports/`); also the audit of an outside pool, Qlib's Alpha158 (`examples/external_alpha158_csi300.json`, values from `scripts/export_alpha158_values.py`) |
| `eval/` | The evaluator used for every number in the paper (`fast_eval.py`), the backtest and the scripts that score a pool or a file of factor values |
| `pools/` | For every run of AlphaPROBE and of the naive loop: the factor pool after each iteration (`pool_1.json` to `pool_20.json`) and the log of the model calls (`llm_usage.jsonl`: model, tokens, time) |
| `results/` | The evaluation and backtest result of every run; for QuantaAlpha and AlphaAgent also the factor lists and the call logs |
| `analysis/` | The scripts behind the tables and figures of the paper and their outputs (`make_tables.py`, `compression_test.py`, `postcutoff.py`, ...) |
| `patches/` | Our changes to the official code of the three frameworks as patches, with the commit each applies to (`commits.json`) |
| `run_scripts/` | The shell scripts that started the runs |
| `scripts/` | Preparation of the price data and export of factor values |

## Quick start

    git clone https://github.com/gta0804/AlphaPROBE && (cd AlphaPROBE && git checkout 872299d)
    export ALPHAPROBE_SRC=$PWD/AlphaPROBE/src
    pip install torch pyqlib pandas numpy pyyaml
    cd toolkit
    python -m alphacheck audit examples/all_csi300_fable52.json --out my_report

The manifests expect qlib price data under `data/qlib/cn_data` and `data/qlib/us_data` in the root of this
repository. See `toolkit/README.md` for the two commands, the input formats and the eight checks.

## What is not here

- **Price data.** They come from public sources; `scripts/` holds the scripts that download and prepare them.
- **The code of the three frameworks.** Clone the official repositories at the commits in
  `patches/commits.json` and apply the patches. The naive loop is part of the AlphaPROBE patch.
- **Factor values of QuantaAlpha and AlphaAgent** (`*.values.npz`, 0.3 to 0.9 GB per run) and the saved
  predictions (`*.pred.pt`). The manifests of these two frameworks refer to the value files; they are produced
  again by `scripts/export_qa_values.py` and `scripts/export_aa_values.py` from a finished run.

Paths that pointed into our working copy were replaced by `/path/to/...`; set them to your own locations.

## License

MIT, see `LICENSE`. The patches modify code of the three frameworks, which remains under the terms of its
authors.

## Contact

Zhao (Joe) Wang, Sail Lab: joe@sail-lab.ai
