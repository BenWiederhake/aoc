#!/usr/bin/env python3

import os
from typing import Optional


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
    # "size // 2" happens to work out for complicated reasons. This isn't trivial!
    for i in range(size // 2):
        next_row = g.next_row(prev_row, curr_row)
        # I don't trust Python's multi-assignment semantics.
        prev_row = curr_row
        curr_row = next_row
    print(f"  Center row: {curr_row}")
    print(f"{curr_row[size // 2]}")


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
