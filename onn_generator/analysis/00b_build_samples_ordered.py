"""Run final_round/scorer/build_samples.py unchanged, but point it at the order-preserving parquet
and write the samples to final_round/scorer/cache/ordered/ (module globals patched, file not edited)."""
import importlib.util, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
spec = importlib.util.spec_from_file_location("bs", os.path.join(ROOT, "final_round", "scorer", "build_samples.py"))
bs = importlib.util.module_from_spec(spec); spec.loader.exec_module(bs)
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data", "payments_ordered.parquet")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "final_round", "scorer", "cache", "ordered")
bs.PARQUET_PATH = src
bs.CACHE_DIR = out
bs.SAMPLE_A_PATH = os.path.join(out, "orig_sample_a.parquet")
bs.SAMPLE_B_PATH = os.path.join(out, "orig_sample_b.parquet")
bs.build_samples(force=True)
