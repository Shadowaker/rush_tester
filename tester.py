#!/usr/bin/env python3
"""Rush01 - Skyscrapers Puzzle Tester & Visualizer"""

import subprocess
import sys
import os

BINARY = os.path.join(os.path.dirname(__file__), "../ex00/rush-01") # edit here for the path to the binary
SPACES = "        " # not tabs because tabs are handled different between s

# ANSI colors
R  = "\033[31m"
G  = "\033[32m"
Y  = "\033[33m"
B  = "\033[34m"
C  = "\033[36m"
W  = "\033[37m"
BO = "\033[1m"
RS = "\033[0m"

TESTS = [
    # (input_string, expected_output, description)
    # expected_output=None means "any valid 4x4 grid"
    ("4 3 2 1 1 2 2 2 4 3 2 1 1 2 2 2", None,       "Subject example"),
    ("1 2 3 2 3 3 2 1 1 2 3 3 2 3 2 1", None,       "Another valid puzzle"),
    ("3 3 2 1 2 1 3 3 4 3 1 2 1 2 2 2", None,       "Decisive valid puzzle"),
    ("2 3 1 3 3 1 2 2 2 1 3 2 2 2 1 3", None,       "No 4s"),
    ("3 2 2 3 2 3 3 2 1 2 3 4 4 3 2 1", "Error\n",  "Symmetric clues"),
    ("1 2 3 4 4 3 2 1 1 2 3 4 4 3 2 1", "Error\n",  "Ascending/descending clues"),
    ("3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3", "Error\n",  "All 3s - unsolvable"),
    ("1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1", "Error\n",  "All 1s - only diagonal solution"),
    ("",                                "Error\n",  "Empty input"),
    ("1 3 2 1 2 2 4 3 2 1 1 2 2 3 1",   "Error\n",  "Too few clues (15)"),
    ("1 3 2 1 2 2 4 3 2 1 1 2 2 3 1 2 4","Error\n", "Too many clues (17)"),
    ("5 3 2 1 2 2 4 3 2 1 1 2 2 3 1 2", "Error\n",  "Clue out of range (5)"),
    ("0 3 2 1 2 2 4 3 2 1 1 2 2 3 1 2", "Error\n",  "Clue out of range (0)"),
    ("1 3 2 a 2 2 4 3 2 1 1 2 2 3 1 2", "Error\n",  "Non-numeric clue"),
]


def run(input_str):
    """Run the binary and return (stdout, timed_out)."""
    try:
        args = [BINARY] + ([input_str] if input_str else [])
        r = subprocess.run(args, capture_output=True, text=True, timeout=5)
        return r.stdout, False
    except subprocess.TimeoutExpired:
        return "", True
    except FileNotFoundError:
        return None, False


def parse_grid(output):
    lines = output.strip().split("\n")
    if len(lines) != 4:
        return None
    grid = []
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            return None
        try:
            grid.append([int(p) for p in parts])
        except ValueError:
            return None
    return grid


def draw_grid(clues, grid):
    """Print the puzzle with clues framing the grid."""
    top    = clues[0:4]
    bot    = clues[4:8]
    left   = clues[8:12]
    right  = clues[12:16]

    pad = "       "
    # Top clues
    print(f"{pad}     {C}{BO}{'   '.join(str(c) for c in top)}{RS}")
    print(f"{pad}     {'v   ' * 4}")
    print(f"{pad}+{'-------+' * 4}")
    for row in range(4):
        cells = " | ".join(f"{BO}{grid[row][col]}{RS}" for col in range(4))
        print(f"{pad}{C}{BO}{left[row]}{RS} →| {cells} |← {C}{BO}{right[row]}{RS}")
        print(f"{pad}+{'-------+' * 4}")
    print(f"{pad}     {'∧   ' * 4}")
    print(f"{pad}     {C}{BO}{'   '.join(str(c) for c in bot)}{RS}")


def main():
    if not os.path.isfile(BINARY):
        print(f"\n{R}Binary not found:{RS} {BINARY}")
        print("Build it: cd ../ex00 && gcc -Wall -Wextra -Werror -o rush-01 *.c\n")
        sys.exit(1)

    passed = 0
    failed = 0

    for i, (inp, expected, desc) in enumerate(TESTS, 1):
        output, timed_out = run(inp)

        if timed_out:
            status = f"{R}{BO}TIMEOUT{RS}"
            ok = False
        elif output is None:
            print(f"\n{R}Binary not found. Aborting.{RS}\n")
            sys.exit(1)
        elif expected is not None:
            ok = (output == expected)
            status = f"{G}{BO}PASS{RS}" if ok else f"{R}{BO}FAIL{RS}"
        else:
            grid = parse_grid(output)
            ok = grid is not None
            status = f"{G}{BO}PASS{RS}" if ok else f"{R}{BO}FAIL{RS}"

        print(f"\n  {BO}[{i:02d}]{RS} {desc}")
        print(f"{SPACES}Input  : {Y}{repr(inp) if inp else '(none)'}{RS}")
        print(f"{SPACES}Status : {status}")

        if timed_out:
            print(f"{SPACES}Output : {R}(timed out){RS}")
        elif output == "Error\n":
            print(f"{SPACES}Output : {Y}Error{RS}")
        elif output:
            parts = inp.split()
            if len(parts) == 16:
                try:
                    clues = [int(p) for p in parts]
                    grid = parse_grid(output)
                    if grid and clues:
                        draw_grid(clues, grid)
                    else:
                        print(f"{SPACES}Output : {repr(output)}")
                except ValueError:
                    print(f"{SPACES}Output : {repr(output)}")
            else:
                print(f"{SPACES}Output : {repr(output)}")
        else:
            print(f"{SPACES}Output : {R}(no output){RS}")

        if ok:
            passed += 1
        else:
            failed += 1
            if expected is not None and not timed_out:
                print(f"{SPACES}Expected: {repr(expected)}")
                print(f"{SPACES}Got     : {repr(output)}")

    total = passed + failed
    color = G if failed == 0 else R
    print(f"\n{BO}{'═' * 56}{RS}")
    print(f"  Result : {color}{BO}{passed}/{total} passed{RS}", end="")
    if failed:
        print(f"  ({R}{failed} failed{RS})", end="")
    print(f"\n{BO}{'═' * 56}{RS}\n")

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
