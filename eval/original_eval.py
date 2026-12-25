"""Run AlphaPROBE's own (slow) evaluation on a saved pool, to check eval/fast_eval.py against it.

Run from third_party/AlphaPROBE (qlib paths come from .env there):
  PYTHONPATH=src ../../env/bin/python ../../eval/original_eval.py POOL.json OUT.txt
"""
import json
import os
import sys
from types import SimpleNamespace

from dotenv import load_dotenv

load_dotenv()

from alphagen.data import expression as exp_module
from alphagen.data.tree import ExpressionParser
from alphagen_qlib.stock_data import StockData
from alpha_knowledge.alpha_knowledge_trainer import AlphaKnowledgeLogger

pool_path, out_path = sys.argv[1], sys.argv[2]
args = SimpleNamespace(cuda=0, instruments='csi300', threshold_ric=0.015, threshold_ricir=0.15, n_factors=15,
                       chunk_size=180, window='inf', label_days=20, corr_threshold=0.95, ridge_alpha=1e-6,
                       use_vif=False, linear_dep_tol=1e-10)
# Initialise qlib with the real data path first; load_test_res carries a placeholder path.
StockData(instrument='csi300', start_time='2020-01-01', end_time='2020-03-31', qlib_path=os.environ['QLIB_PATH_CN'])
parser = ExpressionParser()
exprs = [parser.parse(e) for e in json.load(open(pool_path))['exprs']]
close = exp_module.Feature(exp_module.FeatureType.CLOSE)
logger = AlphaKnowledgeLogger(None, exp_module.Ref(close, -20) / close - 1, os.path.dirname(out_path) or '.', args)
with open(out_path, 'a+') as f:
    logger.load_test_res(SimpleNamespace(state={'exprs': exprs}), f)
