#!/usr/bin/env python3

import os


def solve(seed: str, start: int, length: int) -> str:
    total_string = seed
    # Might drop stuff at the beginning, but that's not so easy to do.
    i = 1
    while len(total_string) < start - 1 + length:
        # Could combine those string ops, but I'm too lazy.
        to_append = total_string[i - 1 : i - 1 + i][::-1]
        print(f"  Appending {to_append}")
        total_string += to_append
        i += 1
    password = total_string[start - 1 : start - 1 + length]
    assert len(password) == length
    return password


def run_specific(data: str) -> None:
    seed, start_str, length_str, empty = data.split("\n")
    assert empty == ""
    assert seed.startswith("Seed: ")
    seed = seed.removeprefix("Seed: ")
    assert start_str.startswith("Password start: ")
    start = int(start_str.removeprefix("Password start: "))
    assert length_str.startswith("Password length: ")
    length = int(length_str.removeprefix("Password length: "))
    solution = solve(seed, start, length)
    print(f"RESULT = {solution}")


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
