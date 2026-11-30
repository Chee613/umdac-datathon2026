"""UMDAC Datathon 2026 Grand Finale - Swift payment generator (Team DDoS, independent build).

Calling __main__() writes output.csv (1,000,000 rows, 20 columns) next to this file. Only files inside
this folder are read; no network. Deterministic for a fixed seed and any PYTHONHASHSEED."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def __main__():
    from gen.pipeline import run
    run(HERE)


if __name__ == "__main__":
    __main__()
