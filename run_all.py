"""Run the offline research pipeline with checked, sequential subprocesses."""

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    """Use this interpreter and a stable hash seed; stop at the first failure."""
    environment = dict(os.environ, PYTHONHASHSEED="0")
    commands = [
        ["-m", "unittest", "-v", "test_adapter", "test_study"],
        ["study.py"],
        ["mixed_experiments.py"],
        ["-m", "unittest", "-v", "test_mixed_labels", "test_registry_evidence"],
        ["maintainer_evidence/test_evidence.py"],
        ["deep_exploration/explore.py"],
        ["deep_exploration/sensitivity.py"],
        ["-m", "unittest", "-v", "test_adapter", "test_study"],
        ["-m", "unittest", "discover", "-s", "deep_exploration", "-v"],
        ["report/build_report.py"],
    ]
    for arguments in commands:
        command = [sys.executable, *arguments]
        print("Running:", " ".join(command), flush=True)
        subprocess.run(command, cwd=ROOT, env=environment, check=True)
    print("All analyses, post-run tests, and report figures completed.")


if __name__ == "__main__":
    main()
