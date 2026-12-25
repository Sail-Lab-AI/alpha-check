"""Run a script with CUDA reported as absent, without touching the GPU driver:  python eval/cpu_only.py SCRIPT.py ARGS...
(For when the driver hangs: even CUDA_VISIBLE_DEVICES= makes torch open the device.)"""
import runpy, sys, torch
torch.cuda.is_available = lambda: False
torch.cuda.device_count = lambda: 0
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
