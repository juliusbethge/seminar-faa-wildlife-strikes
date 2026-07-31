"""Execute the notebooks in pipeline order and save their outputs back into the files.

Each notebook gets a fresh kernel, which is what makes this different from clicking
through them by hand: nothing carries over from a previous run, so a cell that only
works because of a variable left behind by an earlier notebook fails here rather than
in front of a marker.

    .venv/bin/python run_notebooks.py              # 03 to 08, the usual case
    .venv/bin/python run_notebooks.py --all        # including 01 and 02, slow
    .venv/bin/python run_notebooks.py 06 07 08     # a subset, by prefix
    .venv/bin/python run_notebooks.py --check      # run without saving, to test

`01` rebuilds the parquet from the raw archive and `02` rebuilds the population, and
neither changes unless their own code does, so both are skipped by default.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

REPO = Path(__file__).resolve().parent
NOTEBOOKS = REPO / "notebooks"

# the order is the dependency order, not alphabetical chance. 05a to 05e write the
# score files 06 reads, and 06 writes the frozen model 07 and 08 load.
PIPELINE = [
    "01_data_preparation",
    "02_audit_and_population",
    "03_exploratory_analysis",
    "04_features_and_split",
    "05a_baselines",
    "05b_linear_models",
    "05c_tree_ensembles",
    "05d_neural_network",
    "05e_class_imbalance",
    "06_model_selection",
    "07_final_evaluation",
    "08_decision_support",
]
DEFAULT_SKIP = {"01_data_preparation", "02_audit_and_population"}

@contextlib.contextmanager
def muffled_kernel_logs():
    """Drop the kernel process's own logging, which is inherited on this stderr.

    Every kernel start writes a warning about talking over unencrypted TCP, which is
    expected for a local kernel and would otherwise land in the middle of the progress
    line. Nothing from the notebook is lost: cell output and cell errors arrive over
    the Jupyter protocol and are stored in the file, never through this descriptor.

    The redirect is at the file descriptor level rather than on `sys.stderr`, because
    the noise comes from a subprocess that inherited the descriptor itself.
    """
    sys.stderr.flush()
    saved = os.dup(2)
    try:
        with open(os.devnull, "w") as devnull:
            os.dup2(devnull.fileno(), 2)
        yield
    finally:
        os.dup2(saved, 2)
        os.close(saved)


def run(path: Path, save: bool) -> float:
    """Execute one notebook in its own kernel, and write the outputs back into it."""
    notebook = nbformat.read(path, as_version=4)

    # the working directory is `notebooks/`, because the modules resolve data and
    # output paths relative to it. No timeout, since the slow fits take minutes.
    client = NotebookClient(notebook, timeout=None, kernel_name="python3",
                            resources={"metadata": {"path": str(NOTEBOOKS)}})

    started = time.time()
    with muffled_kernel_logs():
        client.execute()
    elapsed = time.time() - started

    if save:
        nbformat.write(notebook, path)
    return elapsed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("only", nargs="*", help="prefixes to run, for example 06 07")
    parser.add_argument("--all", action="store_true", help="include 01 and 02")
    parser.add_argument("--check", action="store_true", help="execute without saving")
    args = parser.parse_args()

    if args.only:
        selected = [n for n in PIPELINE if any(n.startswith(p) for p in args.only)]
    elif args.all:
        selected = list(PIPELINE)
    else:
        selected = [n for n in PIPELINE if n not in DEFAULT_SKIP]

    if not selected:
        print(f"nothing matched {args.only}")
        return 1

    print(f"running {len(selected)} notebooks, saving outputs: {not args.check}\n")
    total = 0.0
    for name in selected:
        path = NOTEBOOKS / f"{name}.ipynb"
        print(f"  {name:<26} ", end="", flush=True)
        try:
            elapsed = run(path, save=not args.check)
        except KeyboardInterrupt:
            # nbclient turns an interrupt into a dead kernel and then an unrelated
            # AssertionError while cleaning it up, so it is caught here and named
            print("interrupted")
            print(f"\nstopped by Ctrl-C during {name}. Notebooks before it were saved, "
                  f"this one was left as it was.")
            return 130
        except CellExecutionError as error:
            print("FAILED\n")
            print(str(error)[-2500:])
            print(f"\nstopped at {name}, the notebooks before it were saved")
            return 1
        except Exception as error:  # a dead kernel, a missing file, anything else
            print("FAILED\n")
            print(f"{type(error).__name__}: {error}")
            print(f"\nstopped at {name}, the notebooks before it were saved")
            return 1
        total += elapsed
        print(f"ok   {elapsed / 60:5.1f} min")

    print(f"\nall {len(selected)} finished in {total / 60:.1f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
