#!/usr/bin/env python3

from math import prod
import os
from typing import Generator, NamedTuple, Optional


CHAR_START = "@"
CHAR_END = "S"  # "Shelter"
CHAR_WALL = "#"
#DEBUG = True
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


class DistanceMap:
    def __init__(self, map_str: str) -> None:
        self.backing_map = map_str.split("\n")
        if self.backing_map[-1] == "":
            # Trailing newline
            self.backing_map.pop()
        # Consistent width?
        assert len(set(len(l) for l in self.backing_map)) == 1
        self.width = len(self.backing_map[0])
        self.height = len(self.backing_map)
        self._distance_map: list[Optional[int]] = [None] * (self.width * self.height)

        self._start_positions = set()
        self._end_positions = set()
        for y, line in enumerate(self.backing_map):
            for x, char in enumerate(line):
                if char == CHAR_START:
                    self._start_positions.add(Location(x, y))
                elif char == CHAR_END:
                    self._end_positions.add(Location(x, y))
        assert len(self._start_positions) == len(self._end_positions)
        self._num_remaining_end_positions = len(self._end_positions)

    def _index(self, loc: Location) -> int:
        assert 0 <= loc.x < self.width and 0 <= loc.y < self.height
        return self.width * loc.y + loc.x

    def get_start_positions(self) -> set[Location]:
        return self._start_positions.copy()

    def some_shelter_not_covered(self) -> bool:
        return self._num_remaining_end_positions != 0

    def visit(self, loc: Location, distance: int) -> None:
        idx = self._index(loc)
        assert self._distance_map[idx] is None
        self._distance_map[idx] = distance
        if self.backing_map[loc.y][loc.x] == CHAR_END:
            self._num_remaining_end_positions -= 1

    def neighbors(self, loc: Location) -> Generator[Location]:
        for dloc in STEP_LOCATIONS:
            new_loc = loc + dloc
            # Is the new location even within bounds?
            if not (0 <= new_loc.x < self.width and 0 <= new_loc.y < self.height):
                continue
            # Yes it is within bounds!
            # Is it free?
            if self.backing_map[new_loc.y][new_loc.x] == CHAR_WALL:
                continue
            # Yes, it is free!
            # Is it already marked? (Skip a few hashset lookups)
            if self._distance_map[self._index(new_loc)] is not None:
                continue
            # No, it is not marked yet!
            yield new_loc

    def shelter_distances(self) -> list[Optional[int]]:
        return [self._distance_map[self._index(loc)] for loc in self._end_positions]


def solve_map(map_str: str):
    distance_map = DistanceMap(map_str)
    closed_set: set[Location] = set()
    open_list: list[Location] = list(distance_map.get_start_positions())
    next_open_list: list[Location] = []
    current_distance = 0
    while distance_map.some_shelter_not_covered():
        if not open_list:
            assert next_open_list
            open_list = next_open_list
            next_open_list = []
            current_distance += 1
        assert open_list
        loc = open_list.pop()
        distance_map.visit(loc, current_distance)
        for n in distance_map.neighbors(loc):
            if n in closed_set:
                continue
            closed_set.add(n)
            next_open_list.append(n)
    indiv_distances = distance_map.shelter_distances()
    if DEBUG:
        for y in range(distance_map.height):
            for x in range(distance_map.width):
                if distance_map.backing_map[y][x] == CHAR_WALL:
                    print(" -#-", end="")
                else:
                    d: Optional[int | str] = distance_map._distance_map[distance_map._index(Location(x, y))]
                    if d is None:
                        d = "-No"
                    print(f" {d:3}", end="")
            print()
        print(f"--> {indiv_distances}")
        print()
    return sum(indiv_distances)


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
