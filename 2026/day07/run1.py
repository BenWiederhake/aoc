#!/usr/bin/env python3

from abc import ABC, abstractmethod
import os
import re
from typing import NamedTuple, Optional


RE_INSN_AT = re.compile(r"^(\w+) is at ([-+]?[0-9]+),([-+]?[0-9]+)$")
RE_INSN_FROM = re.compile(r"^(\w+) is ([-+]?[0-9]+),([-+]?[0-9]+) from (\w+)$")
RE_INSN_BETWEEN = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def selftest() -> None:
    match = RE_INSN_AT.match("A is at 10606,13707")
    assert match and match.groups() == ("A", "10606", "13707"), match and match.groups()
    match = RE_INSN_FROM.match("B is +17,-161 from A")
    assert match and match.groups() == ("B", "+17", "-161", "A"), match and match.groups()
    match = RE_INSN_BETWEEN.match("SHOVEL is between F and C")
    assert match and match.groups() == ("SHOVEL", "F", "C"), match and match.groups()
    assert f"{Location(12, 34)}" == "12,34"


class Location(NamedTuple):
    x: int
    y: int

    def __add__(self, other) -> Location:
        assert isinstance(other, Location)
        return Location(self.x + other.x, self.y + other.y)

    def halve(self) -> Location:
        assert self.x % 2 == 0
        assert self.y % 2 == 0
        return Location(self.x // 2, self.y // 2)

    def __str__(self) -> str:
        return f"{self.x},{self.y}"


def parse_location(x_str: str, y_str: str) -> Location:
    return Location(int(x_str, 10), int(y_str, 10))


class Instruction(ABC):
    @abstractmethod
    def dependencies(self) -> set[str]:
        pass

    @abstractmethod
    def resolve(self, dependent_locations: dict[str, Location]) -> Location:
        pass


class InstructionAt(Instruction):
    def __init__(self, x_str: str, y_str: str) -> None:
        self.location = Location(int(x_str, 10), int(y_str, 10))

    def dependencies(self) -> set[str]:
        return set()

    def resolve(self, dependent_locations: dict[str, Location]) -> Location:
        assert not dependent_locations
        return self.location


class InstructionFrom(Instruction):
    def __init__(self, x_str: str, y_str: str, other: str) -> None:
        self.location = parse_location(x_str, y_str)
        self.other = other

    def dependencies(self) -> set[str]:
        return {self.other}

    def resolve(self, dependent_locations: dict[str, Location]) -> Location:
        assert dependent_locations.keys() == {self.other}
        return self.location + dependent_locations[self.other]


class InstructionBetween(Instruction):
    def __init__(self, p1: str, p2: str) -> None:
        self.p1 = p1
        self.p2 = p2

    def dependencies(self) -> set[str]:
        return {self.p1, self.p2}

    def resolve(self, dependent_locations: dict[str, Location]) -> Location:
        assert dependent_locations.keys() == {self.p1, self.p2}
        return (dependent_locations[self.p1] + dependent_locations[self.p2]).halve()


class Resolver:
    def __init__(self) -> None:
        self.table: dict[str, Optional[Instruction | Location]] = dict()

    def add(self, key: str, insn: Instruction) -> None:
        if key in self.table:
            print(f"  Ignoring duplicate definition of {key} D:")
        self.table[key] = insn

    def resolve(self, name: str) -> Location:
        content = self.table.get(name)
        assert content is not None, name
        if isinstance(content, Location):
            return content
        self.table[name] = None  # Prevent infinite recursion
        insn: Instruction = content
        dependents = insn.dependencies()
        dependent_locations = {
            dependent: self.resolve(dependent)
            for dependent in dependents
        }
        content = insn.resolve(dependent_locations)
        self.table[name] = content
        return content


def parse_insns(lines: list[str]) -> Resolver:
    mapping = Resolver()

    for line in lines:
        match = RE_INSN_AT.match(line)
        if match:
            mapping.add(match.group(1), InstructionAt(match.group(2), match.group(3)))
            continue
        match = RE_INSN_FROM.match(line)
        if match:
            mapping.add(match.group(1), InstructionFrom(match.group(2), match.group(3), match.group(4)))
            continue
        match = RE_INSN_BETWEEN.match(line)
        if match:
            mapping.add(match.group(1), InstructionBetween(match.group(2), match.group(3)))
            continue

    return mapping


def run_specific(lines: list[str]) -> None:
    resolver = parse_insns(lines)
    print(f"  {len(resolver.table)=}")
    print(f"SHOVEL = {resolver.resolve("SHOVEL")}")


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
    selftest()
    run("sample.txt")
    run("input")
