#!/usr/bin/env python3

from abc import ABC, abstractmethod
import os
from typing import Generator


class Instruction(ABC):
    @abstractmethod
    def apply(self, acc: int) -> int:
        pass

    @abstractmethod
    def get_sources_1(self, acc: int) -> Generator[int]:
        yield from []

    def get_sources_many(self, accs: set[int]) -> set[int]:
        return {
            prev
            for acc in accs
            for prev in self.get_sources_1(acc)
        }


class ConditionalInsn(Instruction):
    def __init__(self, insn: Instruction, operator: str, comparator: int) -> None:
        self.insn = insn
        self.operator = operator
        assert operator in "<>"
        self.comparator = comparator

    def _satisfies_condition(self, acc: int) -> bool:
        if self.operator == "<":
            return acc < self.comparator
        else:
            assert self.operator == ">"
            return acc > self.comparator

    def apply(self, acc: int) -> int:
        if self._satisfies_condition(acc):
            return self.insn.apply(acc)
        return acc

    def get_sources_1(self, acc: int) -> Generator[int]:
        """
        Sometimes there's no previous acc, sometimes there's two!
        """
        if not self._satisfies_condition(acc):
            yield acc
        for prev_acc in self.insn.get_sources_1(acc):
            if self._satisfies_condition(prev_acc):
                yield prev_acc


class PlusInsn(Instruction):
    def __init__(self, operand: int) -> None:
        self.operand = operand

    def apply(self, acc: int) -> int:
        return self.operand + acc

    def get_sources_1(self, acc: int) -> Generator[int]:
        # new_acc = op + acc
        # => acc = new_acc - op
        yield acc - self.operand


class MinusInsn(Instruction):
    def __init__(self, operand: int) -> None:
        self.operand = operand

    def apply(self, acc: int) -> int:
        return self.operand - acc

    def get_sources_1(self, acc: int) -> Generator[int]:
        # new_acc = op - acc
        # => acc = op - new_acc
        yield self.operand - acc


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
    prev_set = {2026}
    for i, insn in enumerate(insns[::-1]):
        prev_set = insn.get_sources_many(prev_set)
        print(f"  [{i:3}/{len(insns):3}] -> {len(prev_set)=} {max(prev_set) - min(prev_set) + 1=}")
        # Grows too quickly.
        if len(prev_set) > 10_000_000:
            exit(42)
    print(f"  {prev_set=}")

    # Check:
    sample_acc = next(iter(prev_set))  # "take any"
    print(f"  Checking: {sample_acc}")
    for insn in insns:
        sample_acc = insn.apply(sample_acc)
    print(f"  -> {sample_acc}")
    assert sample_acc == 2026

    print(f"RESULT = {len(prev_set)}")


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
