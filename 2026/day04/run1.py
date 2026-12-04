#!/usr/bin/env python3

from collections import Counter
import os
from typing import Optional


def can_solve(line: str, insn_count: int) -> bool:
    reqs: list[Optional[str]] = [None] * insn_count
    for str_index, c in enumerate(line):
        if c == "?":
            continue
        req_index = str_index % insn_count
        req = reqs[req_index]
        if req is not None and req != c:
            # print(f"Cannot solve {line!r} in {insn_count}: insn #{req_index} needs to be {req!r} for some reason, but {str_index=} is already {c!r} D:")
            return False
        reqs[req_index] = c
    return True


def compute_instructions(line: str) -> int:
    for i in range(1, len(line) + 1):
        if can_solve(line, i):
            return i
    raise AssertionError()


def run_specific(lines: list[str]) -> None:
    instructions = sum(compute_instructions(line) for line in lines)
    print(f"{instructions}")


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
    run("sample_p1_s1a.txt")
    run("sample_p1_s1b.txt")
    run("sample_p1_s2a.txt")
    run("sample_p1_s3a.txt")
    run("sample_p1_s4a.txt")
    run("sample_p1_s5a.txt")
    run("sample_p1_s16a.txt")
    run("input")
