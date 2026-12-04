#!/usr/bin/env python3

from collections import Counter
import os

COLORS = "roygbv"


def run_specific(lines: list[str]) -> None:
    assert len(lines) == 1, len(lines)
    counts = Counter(lines[0])
    work_order = "rvbgyo"
    steps_taken = 0
    color_steps_back = -1
    for next_color in work_order:
        color_steps_back += 1
        if next_color not in counts:
            continue
        steps = counts[next_color]
        assert steps >= 1
        steps_taken += steps * len(COLORS) - color_steps_back
        color_steps_back = 0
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
    run("sample2.txt")
    run("sample3.txt")
    run("sample4.txt")
    run("sample5.txt")
    run("input")
