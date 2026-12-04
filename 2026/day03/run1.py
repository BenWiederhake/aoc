#!/usr/bin/env python3

from collections import Counter
import os


class Forest:
    def __init__(self, forest_lines: list[str]) -> None:
        self.forest_lines = forest_lines
        self.width = len(self.forest_lines[0])
        self.height = len(self.forest_lines)

    def is_tree(self, x: int, y: int) -> bool:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.forest_lines[y][x] == "#"
        return False

    def is_square_at(self, x: int, y: int, size: int) -> bool:
        # GIVEN: There's a tree at (x, y)
        return self.is_tree(x + size, y) \
            and self.is_tree(x, y + size) \
            and self.is_tree(x + size, y + size)

    def count_squares_starting_at(self, x: int, y: int) -> int:
        if not self.is_tree(x, y):
            return 0
        one_past_max_size = min(self.width - x, self.height - y)
        return sum(self.is_square_at(x, y, s) for s in range(1, one_past_max_size))

    def count_all_trees(self) -> int:
        return sum(
            self.count_squares_starting_at(x, y)
            for y in range(self.height)
            for x in range(self.width)
        )


def run_specific(lines: list[str]) -> None:
    forest = Forest(lines)
    squares = forest.count_all_trees()
    print(f"{squares}")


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
    run("sample1a.txt")
    run("sample1b.txt")
    run("sample1c.txt")
    run("sample1d.txt")
    run("sample2a.txt")
    run("sample2b.txt")
    run("sample2c.txt")
    run("sample2d.txt")
    run("sample30.txt")
    run("sample5.txt")
    run("input")
