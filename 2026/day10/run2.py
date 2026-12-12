#!/usr/bin/env python3

import functools
import heapq
from math import prod
import os
from typing import Generator, NamedTuple, Optional

CHAR_START = "@"
CHAR_END = "S"  # "Shelter"
CHAR_WALL = "#"
DEBUG = False


class Location(NamedTuple):
    x: int
    y: int

    def __add__(self, other) -> Location:
        assert isinstance(other, Location)
        return Location(self.x + other.x, self.y + other.y)

    def __str__(self) -> str:
        return f"{self.x},{self.y}"


STEP_LOCATIONS = [
    Location(+1, 0),
    Location(-1, 0),
    Location(0, +1),
    Location(0, -1),
]

Configuration = tuple[Location, ...]


def int_or_die(x: Optional[int]) -> int:
    assert x is not None
    return x


@functools.total_ordering
class AStarEntry(NamedTuple):
    node: Configuration
    distance_traveled: int
    distance_remaining_lowerbound: int
    parent: Optional[AStarEntry]

    def cost_lb(self) -> int:
        return self.distance_traveled + self.distance_remaining_lowerbound

    def __lt__(self, other) -> bool:
        assert isinstance(other, AStarEntry)
        return self.cost_lb() < other.cost_lb()

    def __eq__(self, other) -> bool:
        assert isinstance(other, AStarEntry)
        return self.cost_lb() == other.cost_lb()

    def __str__(self) -> str:
        return f"AStarEntry({self.node=}, {self.distance_traveled=}, {self.distance_remaining_lowerbound=})"


class AStar:
    """
    Ad-hoc implementation of A*.
    Although the element-type is "hardcoded" to "Configuration",
    this class is actually generic and doesn't care about the
    underlying node type, as long as it implements a total order and is hashable.
    """

    def __init__(self, start_node: Configuration) -> None:
        # "distance_remaining_lowerbound" doesn't matter at this point, and 1 is a correct lowerbound anyway (because we know that the initial state is not a solution).
        # A list with only one element is always a correct heap!
        self.heap = [AStarEntry(start_node, 0, 1, None)]
        self.closed_set: set[Configuration] = set()

    def pop(self) -> AStarEntry:
        while True:
            entry = heapq.heappop(self.heap)
            if entry.node in self.closed_set:
                # We already discovered a faster way to get to this node. Skip over it.
                continue
            # Pushing/discovering this state would only be a waste of time, remember it for later:
            self.closed_set.add(entry.node)
            if DEBUG:
                print(f"  popped {entry}")
            return entry

    def push(self, entry: AStarEntry) -> None:
        if entry.node in self.closed_set:
            if DEBUG:
                print(f"  NOT pushing {entry}")
            return
        if DEBUG:
            print(f"  pushing {entry}")
        # I hate the "heapq" API.
        heapq.heappush(self.heap, entry)
        assert len(self.heap) < 1_000_000, entry


class TheMap:
    def __init__(self, map_str: str) -> None:
        self._backing_map = map_str.split("\n")
        if self._backing_map[-1] == "":
            # Trailing newline
            self._backing_map.pop()
        # Consistent width?
        assert len(set(len(l) for l in self._backing_map)) == 1
        self.width = len(self._backing_map[0])
        self.height = len(self._backing_map)

        start_positions = list()
        end_positions = list()
        for y, line in enumerate(self._backing_map):
            for x, char in enumerate(line):
                if char == CHAR_START:
                    start_positions.append(Location(x, y))
                elif char == CHAR_END:
                    end_positions.append(Location(x, y))
        assert len(start_positions) == len(end_positions)
        # Are they properly ordered?
        assert all(
            start_positions[i].x < start_positions[i + 1].x
            for i in range(len(start_positions) - 1)
        )
        assert all(
            end_positions[i].x < end_positions[i + 1].x
            for i in range(len(end_positions) - 1)
        )
        self._start_positions = tuple(start_positions)
        self._end_positions = tuple(end_positions)

        # Prepare a distances map:
        self._distances_map: list[Optional[int]] = [None] * (self.width * self.height)
        open_list = list(self._end_positions)
        next_open_list: list[Location] = []
        dist = 0
        while open_list or next_open_list:
            if not open_list:
                open_list = next_open_list
                next_open_list = []
                dist += 1
            loc = open_list.pop()
            idx = self._index(loc)
            if self._distances_map[idx] is not None:
                continue
            self._distances_map[idx] = dist
            for nconf in self.neighbors_config((loc,)):
                assert len(nconf) == 1
                nloc = nconf[0]
                next_open_list.append(nloc)

    def _index(self, loc: Location) -> int:
        assert 0 <= loc.x < self.width and 0 <= loc.y < self.height
        return self.width * loc.y + loc.x

    def get_start_config(self) -> Configuration:
        return self._start_positions

    def neighbors_config(self, config: Configuration) -> Generator[Configuration]:
        for dloc in STEP_LOCATIONS:
            new_config = tuple(
                self._step(loc, dloc)
                for loc in config
            )
            if config == new_config:
                continue
            yield new_config

    def _step(self, loc: Location, dloc: Location) -> Location:
        new_loc = loc + dloc
        # Is the new location even within bounds?
        if not (0 <= new_loc.x < self.width and 0 <= new_loc.y < self.height):
            return loc
        # Yes it is within bounds!
        # Is it free?
        if self._backing_map[new_loc.y][new_loc.x] == CHAR_WALL:
            return loc
        # Yes, it is free!
        return new_loc

    def estimate_remaining_distance_lowerbound(self, config: Configuration) -> int:
        assert all(
            config[i].x < config[i + 1].x
            for i in range(len(config) - 1)
        )
        assert len(config) == len(self._end_positions)
        distances = [
            int_or_die(self._distances_map[self._index(loc_curr)])
            for loc_curr in config
        ]
        if DEBUG:
            print(f"    {config=} has {distances=}")
        max_distance = max(distances)
        return max_distance

    def generate_neighbors(self, entry: AStarEntry) -> Generator[AStarEntry]:
        for neighbor_config in self.neighbors_config(entry.node):
            remaining = self.estimate_remaining_distance_lowerbound(neighbor_config)
            new_entry = AStarEntry(neighbor_config, entry.distance_traveled + 1, remaining, entry)
            yield new_entry

    def draw(self, config: Configuration) -> None:
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in config:
                    print("@", end="")
                    continue
                orig_char = self._backing_map[y][x]
                if orig_char == CHAR_START:
                    orig_char = ":"
                print(orig_char, end="")
            print()
        print()


def solve_map(map_str: str):
    the_map = TheMap(map_str)
    astar = AStar(the_map.get_start_config())
    while True:  # Uhhh
        entry = astar.pop()
        if entry.distance_remaining_lowerbound == 0:
            print(f" -> FOUND RESULT as {entry}")
            if DEBUG:
                parent: Optional[AStarEntry] = entry
                parents = []
                while parent is not None:
                    parents.append(parent)
                    print(f"   from {parent}:")
                    the_map.draw(parent.node)
                    parent = parent.parent
                print()
                sequence = parents[::-1]
                for i, entry in enumerate(sequence):
                    if i == 0:
                        print("Initial state:")
                    else:
                        print(f"After instruction {i}:")
                    the_map.draw(entry.node)
            return entry.distance_traveled
        for neighbor_entry in the_map.generate_neighbors(entry):
            astar.push(neighbor_entry)


def run_specific(data: str) -> None:
    maps = data.split("\n\n")
    counts = [solve_map(m) for m in maps]
    print(f"  {counts=}")
    print(f"RESULT = {prod(counts)}")


def run(filename: str) -> None:
    if not os.path.exists(filename):
        print(f"Skipping {filename}")
        return
    print(f"Running on {filename}:")
    with open(filename, "r") as fp:
        data = fp.read()
    run_specific(data)


if __name__ == "__main__":
    run("sample.txt")
    run("input")
