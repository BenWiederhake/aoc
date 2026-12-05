#!/usr/bin/env python3

from abc import ABC, abstractmethod
import os
from typing import Optional


MAX_BUTTON_PRESSES = 3


class Operation(ABC):
    @abstractmethod
    def apply(self, number: int) -> int:
        pass


class OctOperation(Operation):
    def __init__(self) -> None:
        pass

    def apply(self, number: int) -> int:
        return int(f"{number:o}")


assert OctOperation().apply(123) == 173, OctOperation().apply(123)
assert OctOperation().apply(173) == 255


class BkspOperation(Operation):
    def __init__(self) -> None:
        pass

    def apply(self, number: int) -> int:
        s = str(number)[:-1]
        if s:
            return int(s)
        else:
            return 0


assert BkspOperation().apply(26) == 2
assert BkspOperation().apply(2) == 0


class ArrowOperation(Operation):
    def __init__(self, needle: str, replacement: str) -> None:
        self.needle = needle
        self.replacement = replacement

    def apply(self, number: int) -> int:
        replaced = str(number).replace(self.needle, self.replacement)
        return int(replaced)


assert ArrowOperation("1", "8").apply(101) == 808
assert ArrowOperation("0", "8").apply(0) == 8


class SlashOperation(Operation):
    def __init__(self, value_str: str) -> None:
        self.value = int(value_str)

    def apply(self, number: int) -> int:
        return number // self.value


assert SlashOperation("7").apply(118) == 16
assert SlashOperation("7").apply(16) == 2


class AsteriskOperation(Operation):
    def __init__(self, value_str: str) -> None:
        self.value = int(value_str)

    def apply(self, number: int) -> int:
        return number * self.value


assert AsteriskOperation("11").apply(0) == 0
assert AsteriskOperation("11").apply(123) == 1353


class DigitOperation(Operation):
    def __init__(self, value_str: str) -> None:
        assert len(value_str) == 1, value_str
        self.value = int(value_str)

    def apply(self, number: int) -> int:
        return number * 10 + self.value


assert DigitOperation("3").apply(0) == 3
assert DigitOperation("3").apply(3) == 33


def parse_operation(desc: str) -> Operation:
    assert desc.startswith("[") and desc.endswith("]"), desc
    bare = desc[1 : -1]
    if bare == "oct":
        return OctOperation()
    if bare == "bksp":
        return BkspOperation()
    if bare.startswith("/"):
        return SlashOperation(bare[len("/"):])
    if bare.startswith("*"):
        return AsteriskOperation(bare[len("*"):])
    arrow_parts = bare.split("->")
    if len(arrow_parts) != 1:
        assert len(arrow_parts) == 2
        return ArrowOperation(arrow_parts[0], arrow_parts[1])
    # Otherwise, it should be a single digit:
    return DigitOperation(bare)


def run_specific(lines: list[str]) -> None:
    assert len(lines) == 1
    ops = [parse_operation(part) for part in lines[0].split(" ")]
    # Use "-1" as placeholder to denote "next level".
    queue = [0, -1]
    current_element_is_after_ops = 0
    seen = {0}
    queue_index = 0
    while current_element_is_after_ops < MAX_BUTTON_PRESSES:
        assert len(queue) < 100, current_element_is_after_ops
        current_element = queue[queue_index]
        # print(f"{current_element=}")
        queue_index += 1
        if current_element == -1:
            queue.append(-1)
            current_element_is_after_ops += 1
            continue
        for op in ops:
            child = op.apply(current_element)
            # print(f"  {op=} -> {child=}")
            if child in seen:
                continue
            # print("    added")
            seen.add(child)
            queue.append(child)
    print(f"{len(seen)=}")
    print(f"{sum(seen)=}")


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
