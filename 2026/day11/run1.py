#!/usr/bin/env python3

from abc import ABC, abstractmethod
import os
#from typing import Generator, NamedTuple, Optional


CHAR_START = "@"
CHAR_END = "S"  # "Shelter"
CHAR_WALL = "#"
#DEBUG = True
DEBUG = False


class Instruction(ABC):
    @abstractmethod
    def apply(self, acc: int) -> int:
        pass


class ConditionalInsn(Instruction):
    def __init__(self, insn: Instruction, operator: str, comparator: int) -> None:
        self.insn = insn
        self.operator = operator
        assert operator in "<>"
        self.comparator = comparator

    def apply(self, acc: int) -> int:
        if self.operator == "<":
            condition_satisfied = acc < self.comparator
        else:
            assert self.operator == ">"
            condition_satisfied = acc > self.comparator
        if condition_satisfied:
            return self.insn.apply(acc)
        return acc


class PlusInsn(Instruction):
    def __init__(self, operand: int) -> None:
        self.operand = operand

    def apply(self, acc: int) -> int:
        return self.operand + acc


class MinusInsn(Instruction):
    def __init__(self, operand: int) -> None:
        self.operand = operand

    def apply(self, acc: int) -> int:
        return self.operand - acc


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
    acc = 2026
    for line in lines:
        acc = parse_insn(line).apply(acc)
    print(f"RESULT = {acc}")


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
