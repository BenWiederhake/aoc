#!/usr/bin/env python3

from abc import ABC, abstractmethod
import functools
import os
from typing import Generator, NamedTuple, Optional


@functools.total_ordering
class ClosedInterval(NamedTuple):
    lo: int
    hi: int

    def try_merge_higher(self, other: ClosedInterval) -> Optional[ClosedInterval]:
        # Nonempty:
        assert self.lo <= self.hi
        assert other.lo <= other.hi
        # Properly ordered:
        assert self.lo <= other.lo

        if other.lo > self.hi + 1:
            # There's a gap between "self" and "other": Can't merge!
            return None
        # Maybe that's a no-op, but either way: Replace the two intervals by just one.
        return ClosedInterval(self.lo, max(self.hi, other.hi))

    def __lt__(self, other) -> bool:
        assert isinstance(other, ClosedInterval)
        return self.lo < other.lo

    def __eq__(self, other) -> bool:
        assert isinstance(other, ClosedInterval)
        return self.lo == other.lo

    def __str__(self) -> str:
        return f"[{self.lo}; {self.hi}]"


class Instruction(ABC):
    @abstractmethod
    def apply(self, acc: int) -> int:
        pass

    @abstractmethod
    def get_sources_1(self, acc: ClosedInterval) -> Generator[ClosedInterval]:
        """
        Might return overlapping intervals
        """
        yield from []

    def get_sources_many(self, accs: list[ClosedInterval]) -> list[ClosedInterval]:
        results = [
            prev_interval
            for acc in accs
            for prev_interval in self.get_sources_1(acc)
        ]
        results.sort()
        merged_results: list[ClosedInterval] = []
        for interval in results:
            assert interval.lo <= interval.hi
            merged = None
            if merged_results:
                merged = merged_results[-1].try_merge_higher(interval)
            if merged is None:
                merged_results.append(interval)
            else:
                merged_results[-1] = merged
        return merged_results


class Halfline(NamedTuple):
    less_than: bool  # Otherwise, it's "greater than".
    critical_point: int

    def contains(self, pt: int) -> bool:
        if self.less_than:
            return pt < self.critical_point
        else:
            return pt > self.critical_point

    def invert(self) -> Halfline:
        if self.less_than:
            # "not (less than 10)" is "greater equal 10" is "greater than 9"
            return Halfline(False, self.critical_point - 1)
        else:
            # "not (greater than 10)" is "less equal 10" is "less than 11"
            return Halfline(True, self.critical_point + 1)

    def clip(self, interval: ClosedInterval) -> Optional[ClosedInterval]:
        assert interval.lo <= interval.hi
        new_lo = interval.lo
        new_hi = interval.hi
        if self.less_than:
            new_hi = min(self.critical_point - 1, new_hi)
        else:  # "greater than"
            new_lo = max(self.critical_point + 1, new_lo)
        if new_lo > new_hi:
            return None
        return ClosedInterval(new_lo, new_hi)


class ConditionalInsn(Instruction):
    def __init__(self, insn: Instruction, operator: str, comparator: int) -> None:
        self.insn = insn
        assert operator in ["<", ">"]
        self.condition = Halfline(operator == "<", comparator)

    def apply(self, acc: int) -> int:
        if self.condition.contains(acc):
            return self.insn.apply(acc)
        return acc

    def get_sources_1(self, acc: ClosedInterval) -> Generator[ClosedInterval]:
        deadzone = self.condition.invert().clip(acc)
        if deadzone is not None:
            yield deadzone

        # Now, handle the transformation case:
        for prev_acc in self.insn.get_sources_1(acc):
            assert prev_acc.lo <= prev_acc.hi
            match = self.condition.clip(prev_acc)
            if match is not None:
                yield match


class PlusInsn(Instruction):
    def __init__(self, operand: int) -> None:
        self.operand = operand

    def apply(self, acc: int) -> int:
        return self.operand + acc

    def get_sources_1(self, acc: ClosedInterval) -> Generator[ClosedInterval]:
        assert acc.lo <= acc.hi
        # new_acc = op + acc
        # => acc = new_acc - op
        yield ClosedInterval(
            acc.lo - self.operand,
            acc.hi - self.operand,
        )


class MinusInsn(Instruction):
    def __init__(self, operand: int) -> None:
        self.operand = operand

    def apply(self, acc: int) -> int:
        return self.operand - acc

    def get_sources_1(self, acc: ClosedInterval) -> Generator[ClosedInterval]:
        assert acc.lo <= acc.hi
        # new_acc = op - acc
        # => acc = op - new_acc
        yield ClosedInterval(
            # NOTE: must reverse order here!
            self.operand - acc.hi,
            self.operand - acc.lo,
        )


def parse_insn(line: str) -> Instruction:
    line = line.removeprefix("acc = ")
    conditional_parts = line.split(" if acc ")
    assert 1 <= len(conditional_parts) <= 2
    if len(conditional_parts) == 2:
        return ConditionalInsn(parse_insn(conditional_parts[0]), conditional_parts[1][0], int(conditional_parts[1][1:]))
    del conditional_parts
    plus_parts = line.split(" + ")
    assert 1 <= len(plus_parts) <= 2
    if len(plus_parts) == 2:
        assert plus_parts[0] == "acc"
        return PlusInsn(int(plus_parts[1]))
    del plus_parts
    minus_parts = line.split(" - ")
    if len(minus_parts) == 2:
        assert minus_parts[1] == "acc"
        return MinusInsn(int(minus_parts[0]))
    raise ValueError(line)


def run_specific(data: str) -> None:
    lines = data.split("\n")
    if lines[-1] == "":
        lines.pop()
    insns = [parse_insn(line) for line in lines]
    prev_accs = [ClosedInterval(2026, 2026)]
    for i, insn in enumerate(insns[::-1]):
        # print(f"  [{i:3}/{len(insns):3}]: reversing {insn} on {prev_accs}")
        prev_accs = insn.get_sources_many(prev_accs)
        print(f"  [{i:3}/{len(insns):3}] ->")
        print(f"    #intervals: {len(prev_accs)=}")
        print(f"    actual size: {sum(i.hi - i.lo + 1 for i in prev_accs)=}")
        print(f"    size plus gaps: {prev_accs[-1].hi - prev_accs[0].lo + 1=}")
        # Grows too quickly.
        if len(prev_accs) > 10_000_000:
            exit(42)
    # print(f"  {prev_accs=}")

    # Check:
    sample_acc = next(iter(prev_accs)).lo  # "take any"
    print(f"  Checking: {sample_acc}")
    for insn in insns:
        sample_acc = insn.apply(sample_acc)
    print(f"  -> {sample_acc}")

    assert sample_acc == 2026

    print(f"RESULT = {sum(i.hi - i.lo + 1 for i in prev_accs)}")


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
