#!/usr/bin/env python3

from collections import Counter
import os


def run_specific(lines: list[str]) -> None:
    c = Counter(lines)
    product = 1
    for value, count_ in c.most_common()[-3:]:
        product *= int(value)
    print(f"{product=}")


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
