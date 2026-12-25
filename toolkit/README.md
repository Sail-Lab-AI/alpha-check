# alphacheck

Checks for results of LLM-based formulaic alpha mining. Given the factor pools that a mining method produced,
`alphacheck` scores them with one fixed evaluator and runs eight checks that a single test-period IC does not
cover. It makes no model calls: it works on saved pools.

Version 0.1.0, first working version.

## Install

`alphacheck` uses the expression engine, the data loader and the metric function of the official AlphaPROBE code
(which builds on alphagen), and qlib data.

    git clone <AlphaPROBE repository> AlphaPROBE          # tested with commit 872299d
    export ALPHAPROBE_SRC=$PWD/AlphaPROBE/src
    pip install torch pyqlib pandas numpy pyyaml           # tested: Python 3.11, torch 2.4.0, qlib 0.9.6
    cd toolkit && python -m alphacheck --help

## Two commands

**Score one pool**

    python -m alphacheck score POOL --market csi300 --qlib_path DATA [--metric ic|ric] [--order_shuffles 20]
           [--later_end 2026-10-28] [--valid_start ... --valid_end ... --test_start ... --test_end ...] [--out X.json]

prints IC, rank IC and their ICIR of the combined signal on the validation and the test period, and the backtest
of the AlphaPROBE paper (buy the top 20% each day, hold 20 days, long only, round-trip cost 0.1%; the assumptions
that the paper leaves open are listed in `alphacheck/backtest.py`).

**Audit a method**

    python -m alphacheck audit MANIFEST.yaml [--out DIR]

writes `report.md` and `report.json`. The manifest lists the runs of the method, the runs of a matched baseline
(the same model and budget without the method), the seed pool, the market and the periods; see
`examples/csi300_fable52.yaml`.

| Check | Question | Needs |
|---|---|---|
| C1 seed reference | Does the search beat its starting pool, scored with no model call? | `seed_pool` |
| C2 matched baseline | Is the gain from the method or from the model? Difference and Welch t over runs. | `baseline`, 3 runs each (warning below 3) |
| C3 order sensitivity | Does the score depend on the order of the factors in the pool file? Saved order, mean and sd over random orders, all passing factors. | pools in which more factors pass the thresholds than are used (15) |
| C4 noise | Is the difference to the baseline larger than the spread between runs and the spread from the order? | C2, C3 |
| C5 course of the search | What do later calls add? Score and mining-period single-factor rank IC of saved snapshots. | `snapshots` per run |
| C6 later period | Does the order of the test period last? Same pools on a window after the test period; correlation across runs between test and later score. | `later_end` and data that reach `label_days` past it |
| C7 factor level | Do the single factors hold up? Rank IC on the mining and on the test period, sign kept, correlation between factors, expression length. | nothing more |
| C8 cost | Calls, tokens and dollars per run. | `usage` log per run, `prices` |

A check whose input is missing is reported as not run, with a warning; it is never filled in.

## Inputs

- **Expression pool** (`.json`): `{"exprs": ["TsMean(Div($close,$open),10)", ...]}` in the operator language of
  AlphaPROBE / alphagen over `$open $high $low $close $volume $vwap`.
- **Factor values** (`.npz`): arrays `values` [factors, dates, stocks] (float32), `names`, `dates` (YYYY-MM-DD),
  `stocks` (qlib codes), optional `skipped` (a JSON string). For methods with another expression language.
  Values are restricted to the index members of each day and normalized by day, as an expression would be.
- **Usage log** (`.jsonl`): one line per model call with `model`, `input_tokens`, `output_tokens` (and the
  optional cache token fields of the Anthropic API). Prices come from the manifest (`prices: {model: [in, out]}`,
  USD per million tokens); without a price, only calls and tokens are reported.
- **Periods**: `mining_start`, `valid_start`, `valid_end`, `test_start`, `test_end`, `later_end`. The mining
  period ends `label_days` before `valid_start`.

## The evaluator

The final evaluation of AlphaPROBE: on each day the factors whose past rank IC and rank ICIR exceed 0.015 and
0.15 are selected, at most 15 of them in pool order, and combined by a linear regression fitted on all earlier
days. `alphacheck/fast_eval.py` computes the same numbers faster. With `metric: ric` the headline score is the
rank IC; use it when the report warns that the prediction is nearly constant on some days, because the official
Pearson IC skips the division by the standard deviation on such days (this happens on the S&P 500).

## Data

- China: the public qlib daily data (for example the community release at github.com/chenditc/investment_data),
  with the instrument lists `csi300`, `csi500`.
- US: Yahoo prices cannot be redistributed. `../scripts/fetch_yahoo_daily.py` and `../scripts/write_instruments.py`
  rebuild a qlib store for the S&P 500. Yahoo drops most delisted stocks, so the store has survivorship bias,
  and `$vwap` is approximated by (high+low+close)/3.
- The data loader takes the region from the path: a path that contains `us` is read as a US store.

## Adding a method

Export what the method produced, nothing else is needed.

- A method that writes expressions in the AlphaPROBE language: save `{"exprs": [...]}` after each iteration.
- Any other method: compute the factor values and save the `.npz` above. Two exporters exist as scripts:
  `../scripts/export_qa_values.py` (QuantaAlpha) and `../scripts/export_aa_values.py` (AlphaAgent);
  `../scripts/merge_values.py` pools several trials.
- The matched baseline we used is the naive loop of the patched AlphaPROBE (`train_new_work.py --naive`).

## Limits

- Price-volume factors on daily bars and one evaluator (linear combination, 20-day label by default).
  Other labels work through `--label_days`; other combination models are not included.
- C3 applies only when more factors pass the thresholds than the evaluator uses.
- C5 needs snapshots, which only methods that save intermediate pools provide.
- C6 on value inputs needs values that cover the later window.
- The t statistics are not corrected for multiple comparisons, and with three runs they are rough.
- Mining itself is not part of the toolkit.

## Two properties of the evaluator to know

- **Linearly dependent factors.** When the selected factors are exactly dependent on a day (for example a factor and its negative), the original combination code gives a result that depends on the device and on rows that should not matter. `alphacheck` uses the minimum-norm least-squares solution on such days. Days and pools without dependent factors are scored exactly as by the original code. The report lists the number of such days per run (`n_fallback_days`).
- **CPU and GPU.** The rank operators of the expression engine treat tied values differently on CPU and GPU, so the score of some pools differs between devices. The report records the device; compare runs scored on the same one (`device` in the manifest, `--device` for `score`).
- **After the test period (C6).** The IC of the test and the later period in this check is computed from adjusted closing prices over the index members of each day. `later_device` in the manifest sets the device of this pass; the example manifests for CSI300 use `cpu`, which is how the paper's table of the later period was computed.
