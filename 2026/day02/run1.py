#!/usr/bin/env python3

import os

COLORS = "roygbv"


def run_specific(lines: list[str]) -> None:
    assert len(lines) == 1, len(lines)
    line = lines[0]
    steps_taken = 0
    for c in line:
        current_remainder = steps_taken % len(COLORS)
        next_remainder = COLORS.index(c)
        steps_to_take = (next_remainder + len(COLORS) - current_remainder) % len(COLORS)
        if steps_to_take == 0:
            steps_to_take = len(COLORS)
        steps_taken += steps_to_take
    print(f"{steps_taken}")


def run(filename: str) -> None:
    if not os.path.exists(filename):
        print(f"Skipping {filename}")
        return
    print(f"Running on {filename}:")
    with open(filename, "r") as fp:
        lines = fp.read().split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    run_specific(lines)


if __name__ == "__main__":
    run("sample.txt")
    run("input")
