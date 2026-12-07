#!/usr/bin/env python3

import os
from typing import Optional


GIVEN_COORDS = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}
# "12" = (-18, 29)
# "13" = (9, 5)
# "12" + 2 * "13" = (0, 39)
# ("12" + 2 * "13") / 39 = (0, 1)
# (1 / 39) "12" + (2 / 39) * "13" = (0, 1)
# (-5 / 39) "12" + (-10 / 39) * "13" = (0, -5)
# (-5 / 39) "12" + (29 / 39) * "13" = (9, 0)
# (-5 / 9*39) "12" + (29 / 9*39) * "13" = (1, 0)
COEFF_X = {
    "12": -5 / (9 * 39),
    "13": 29 / (9 * 39),
}
COEFF_Y = {
    "12": 1 / 39,
    "13": 2 / 39,
}

INTERESTING_IDS = set(GIVEN_COORDS.keys()).union({2026})


class Graph:
    def __init__(self) -> None:
        """
        Constructs an empty graph.
        The final result must be at least 2x2.
        """
        self._bidi_conns: dict[int, set[int]] = dict()

    def num_nodes(self) -> int:
        return len(self._bidi_conns)

    def count_edges(self) -> int:
        num_halfedges = sum(len(neighbors) for neighbors in self._bidi_conns.values())
        assert num_halfedges % 2 == 0
        return num_halfedges // 2

    def add_edge(self, a: int, b: int) -> None:
        self._add_half_edge(a, b)
        self._add_half_edge(b, a)

    def _add_half_edge(self, a: int, b: int) -> None:
        if a not in self._bidi_conns:
            self._bidi_conns[a] = {b}
        else:
            self._bidi_conns[a].add(b)

    def find_any_corner(self) -> int:
        for node, neighbors in self._bidi_conns.items():
            if len(neighbors) == 2:
                return node
        raise AssertionError("Should never happen?!")

    def find_any_edge_row(self) -> list[int]:
        row = [self.find_any_corner()]
        size = round(self.num_nodes() ** 0.5)
        for _ in range(1, size):
            neighbors = self._bidi_conns[row[-1]]
            candidate: Optional[int] = None
            current_degree: Optional[int] = None
            for neighbor in neighbors:
                if len(row) >= 2 and row[-2] == neighbor:
                    # Don't go backwards
                    continue
                degree = len(self._bidi_conns[neighbor])
                if current_degree is None or degree < current_degree:
                    candidate = neighbor
                    current_degree = degree
            assert candidate is not None
            row.append(candidate)
        print(f"  edge row: {row}")
        return row

    def next_row(self, prev_row: list[int], curr_row: list[int]) -> list[int]:
        size = len(curr_row)
        assert len(prev_row) == size
        row = []
        for i in range(size):
            excluded = {prev_row[i]}
            if 0 <= i - 1:
                excluded.add(curr_row[i - 1])
            if i + 1 < size:
                excluded.add(curr_row[i + 1])
            neighbors = self._bidi_conns[curr_row[i]]
            remaining = list(neighbors.difference(excluded))
            assert len(remaining) == 1, (prev_row, curr_row, i, excluded, neighbors)
            row.append(remaining[0])
        return row


class Vec:
    def __init__(self, e1: int | float, e2: int | float) -> None:
        self.e1 = float(e1)
        self.e2 = float(e2)

    def __repr__(self) -> str:
        return f"<{self.e1}, {self.e2}>"

    def __sub__(self, other) -> Vec:
        assert isinstance(other, Vec)
        return Vec(
            self.e1 - other.e1,
            self.e2 - other.e2,
        )

    def __add__(self, other) -> Vec:
        assert isinstance(other, Vec)
        return Vec(
            self.e1 + other.e1,
            self.e2 + other.e2,
        )

    def __mul__(self, other) -> Vec:
        assert isinstance(other, float)
        return Vec(
            self.e1 * other,
            self.e2 * other,
        )


def parse_graph(lines: list[str]) -> Graph:
    g = Graph()
    for line in lines:
        a_str, b_parts = line.split("-")
        a = int(a_str)
        for b_str in b_parts.split(","):
            b = int(b_str)
            g.add_edge(a, b)
    num_nodes = g.num_nodes()
    num_edges = g.count_edges()
    size = round(num_nodes ** 0.5)
    assert size ** 2 == num_nodes, (num_nodes, num_edges, size)
    assert 2 * size * (size - 1) == num_edges, (num_nodes, num_edges, size)
    print(f"  read graph of size {size}**2")
    return g


def run_specific(lines: list[str]) -> None:
    g = parse_graph(lines)
    size = round(g.num_nodes() ** 0.5)
    assert size % 2 == 1, "Can't have the middle of an even list?!"
    curr_row: list[int] = g.find_any_edge_row()
    prev_row: list[int] = [-1] * size
    grid = [curr_row]
    for _ in range(1, size):
        next_row = g.next_row(prev_row, curr_row)
        # I don't trust Python's multi-assignment semantics.
        prev_row = curr_row
        curr_row = next_row
        grid.append(curr_row)
    assert len(grid) == size
    del curr_row, prev_row, next_row, g

    important_points: dict[int, Vec] = dict()
    for y, row in enumerate(grid):
        for x, node_id in enumerate(row):
            if node_id not in INTERESTING_IDS:
                continue
            assert node_id not in important_points, (node_id, important_points, x, y)
            important_points[node_id] = Vec(x, y)
    print(f"  {important_points=}")
    v12 = important_points[2] - important_points[1]
    v13 = important_points[3] - important_points[1]
    print(f"  {v12=} {v13=}")
    elven_x = v12 * COEFF_X["12"] + v13 * COEFF_X["13"]
    elven_y = v12 * COEFF_Y["12"] + v13 * COEFF_Y["13"]
    print(f"  {elven_x=} {elven_y=}")

    # Sigh, need to invert.
    inv_det = 1 / (elven_x.e1 * elven_y.e2 - elven_x.e2 * elven_y.e1)
    my_x = Vec(elven_y.e2, elven_y.e1) * inv_det
    my_y = Vec(elven_x.e2, elven_x.e1) * inv_det
    print(f"  {my_x=} {my_y=}")

    def transform_mine_to_elven(p: Vec) -> Vec:
        print(f"  Transforming {p=}")
        p1 = p - important_points[1]
        print(f"    {p1=}")
        pe1 = my_x * p1.e1 + my_y * p1.e2
        print(f"    {pe1=}")
        return pe1 + Vec(*GIVEN_COORDS[1])

    for interesting_id in INTERESTING_IDS:
        maybe_given = GIVEN_COORDS.get(interesting_id)
        print(f"  {interesting_id} -> {transform_mine_to_elven(important_points[interesting_id])}, should be {maybe_given}")
    assert len(important_points) == len(INTERESTING_IDS)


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
    run("sample2.txt")
    run("input")
