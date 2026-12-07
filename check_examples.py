"""Check the examples included with a PlainForth release."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def check_output(command, expected):
    result = subprocess.run(
        command,
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=15,
    )
    actual = result.stdout.split()
    if actual != expected.split():
        raise SystemExit(
            f"{' '.join(command)} produced {actual!r}, expected {expected.split()!r}"
        )
    print(f"PASS {' '.join(command[1:])}: {' '.join(actual)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gforth", action="store_true", help="also run Gforth examples")
    args = parser.parse_args()

    for example, expected in (
        ("examples/square.pf", "49"),
        ("examples/signed_division.fs", "49 2 -2 -2 2"),
        ("examples/signed_division.pf", "49 2 -2 -2 2"),
    ):
        check_output([sys.executable, "plainforth.py", example], expected)

    if args.gforth:
        executable = shutil.which("gforth")
        if executable is None:
            parser.error("--gforth requires gforth on PATH")
        check_output(
            [executable, "examples/signed_division.fs", "-e", "bye"],
            "49 2 -3 -3 2",
        )
        check_output(
            [executable, "examples/gforth_explicit_division.fs", "-e", "bye"],
            "-2 -3 -2 -3",
        )


if __name__ == "__main__":
    main()
