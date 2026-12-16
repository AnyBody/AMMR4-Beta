"""Load an AnyScript model with AnyBodyCon and optionally run operations.

Usage (from the repository root):
    pixi run -e test python .github/skills/load-and-test-model/scripts/load_model.py <main.any> [operation ...]

Example:
    ... load_model.py Application/Examples/Squat/Squat.main.any Main.RunApplication

Prints "OK" and exits with 0 on success; prints the AnyBody errors and exits with 1 on failure.
Use --dump to print summary statistics of variables, e.g. to compare results before and after a refactoring.
"""

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from anypytools import AnyPyProcess
from anypytools.macro_commands import Dump, Load, OperationRun


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mainfile", type=Path, help="AnyScript main file to load")
    parser.add_argument("operations", nargs="*", help="Operations to run after loading, e.g. Main.RunApplication")
    parser.add_argument("--timeout", type=int, default=3600, help="Timeout in seconds (default 3600)")
    parser.add_argument(
        "--dump",
        action="append",
        default=[],
        metavar="VARIABLE",
        help="Variable to dump after the operations, e.g. Main.Study.Output.MaxMuscleActivity (repeatable)",
    )
    args = parser.parse_args()

    mainfile = args.mainfile.resolve()
    if not mainfile.is_file():
        print(f"File not found: {mainfile}")
        return 2

    macro = [Load(str(mainfile))] + [OperationRun(op) for op in args.operations] + [Dump(v) for v in args.dump]
    # Run in a temporary folder so AnyPyTools' failure logs do not end up in the repository.
    workdir = tempfile.mkdtemp(prefix="ammr_load_")
    result = AnyPyProcess(silent=True, timeout=args.timeout).start_macro(macro, folderlist=[workdir])[0]

    errors = result.get("ERROR", [])
    if errors:
        for err in errors:
            print(err)
        print(f"Log files: {workdir}")
        return 1
    shutil.rmtree(workdir, ignore_errors=True)
    for var in args.dump:
        value = np.asarray(result.get(var))
        if value.dtype.kind in "fiu" and value.size:
            print(f"{var}: shape={value.shape} min={value.min():.6g} max={value.max():.6g} mean={value.mean():.6g}")
        else:
            print(f"{var}: {value}")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
