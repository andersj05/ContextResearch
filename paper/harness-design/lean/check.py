"""Build the paper's Lean modules and audit their transitive axioms."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lake", type=Path, help="path to the Lake executable")
    args = parser.parse_args()
    local = (HERE / "../../../build/lean-tools/lean-4.24.0-windows/bin/lake.exe").resolve()
    lake = args.lake or shutil.which("lake") or (local if local.is_file() else None)
    if not lake:
        parser.error("Install elan as described in README.md or supply --lake PATH.")
    lake = Path(lake).resolve()
    env = {**os.environ, "PATH": str(lake.parent) + os.pathsep + os.environ["PATH"]}
    version = subprocess.check_output([lake, "env", "lean", "--version"], cwd=HERE,
                                      env=env, text=True)
    pin = (HERE / "lean-toolchain").read_text().strip().split(":v")[-1]
    if not re.search(rf"\bversion {re.escape(pin)}(?=[, )])", version):
        parser.error(f"The pinned Lean version is {pin}. Found {version.strip()}")
    print(version.strip(), flush=True)
    subprocess.run([lake, "build"], cwd=HERE, env=env, check=True)
    subprocess.run([lake, "env", "lean", "Audit.lean"], cwd=HERE, env=env, check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
