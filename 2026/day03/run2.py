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

    def is_square_at(self, x: int, y: int, dx: int, dy: int) -> bool:
        # GIVEN: There's a tree at (x, y)
        assert 0 < dx
        assert 0 <= dy
        return self.is_tree(x + dx, y + dy) \
            and self.is_tree(x + dx - dy, y + dy + dx) \
            and self.is_tree(x - dy, y + dx)

    def one_past_max_dx(self, x: int, y: int) -> int:
        # Must ensure x + dx < self.width
        # Must ensure y + dx < self.height
        return min(self.width - x, self.height - y)

    def one_past_max_dy(self, x: int, y: int, dx: int) -> int:
        # Must ensure y + dy < self.height (follows from the next)
        # Must ensure y + dx + dy < self.height
        # Must ensure 0 <= x - dy
        return min(self.height - y - dx, x + 1)

    def count_squares_starting_at(self, x: int, y: int) -> int:
        if not self.is_tree(x, y):
            return 0
        return sum(
            self.is_square_at(x, y, dx, dy)
            for dx in range(1, self.one_past_max_dx(x, y))
            for dy in range(0, self.one_past_max_dy(x, y, dx))
        )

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
    run("sample_p2_196.txt")
    run("sample_p2_1a.txt")
    run("sample_p2_1b.txt")
    run("sample_p2_1c.txt")
    run("sample_p2_1d.txt")
    run("sample_p2_5.txt")
    run("sample_p2_6a.txt")
    run("sample_p2_6b.txt")
    print("--")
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
    print("--")
    run("input")
