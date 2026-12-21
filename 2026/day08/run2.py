#!/usr/bin/env python3

from math import floor
import os


OFFSET = 100_000_000_000_000
DEBUG = False


def sqrt_floor(n: int) -> int:
    sqrt_guess = floor(n ** 0.5)
    # However, floating point perhaps messed up the lower bits a little.
    # Try to repair them:
    while sqrt_guess * sqrt_guess > n:
        print("  (isqrt correction DOWN)")
        sqrt_guess -= 1
    while (sqrt_guess + 1) * (sqrt_guess + 1) < n:
        print("  (isqrt correction UP)")
        sqrt_guess += 1
    return sqrt_guess


def get_orig_position0(seed_len: int, requested_index0: int) -> int:
    while requested_index0 >= seed_len:
        # first character of iteration "1" is at seed_len + 0
        # first character of iteration "2" is at seed_len + 0 + 1
        # first character of iteration "3" is at seed_len + 0 + 1 + 2
        # first character of iteration "n" is at seed_len + n(n-1)/2
        # kth character of iteration "n" is at seed_len + n(n-1)/2 + k
        # So, given an index i, we can do algebra:
        #   i = seed_len + n(n-1)/2 + k
        #   n(n-1)/2 = i - seed_len - k
        #   n(n-1) - 2i + 2seed_len + 2k
        #   n² - n - 2i + 2seed_len + 2k
        #   n = (1 ± sqrt(1 - 4(- 2i + 2seed_len + 2k))) / 2
        #   (negative solution obviously doesn't make sense)
        #   n = (1 + sqrt(1 - 4(- 2i + 2seed_len + 2k))) / 2
        n = (1 + sqrt_floor(1 - 4 * (-2 * requested_index0 + 2 * seed_len))) // 2
        copy_start = seed_len + (n * (n - 1)) // 2
        copy_end = seed_len + ((n + 1) * n) // 2
        assert copy_end - copy_start == n, (requested_index0, seed_len, n)
        assert copy_start <= requested_index0 < copy_end, (requested_index0, seed_len, n)
        k0 = requested_index0 - copy_start
        if DEBUG:
            print(f"  {requested_index0=} -> {n=} {k0=} {copy_start=} {copy_end=}")
        # Remember: "n" is 1-indexed!
        source_start = n - 1
        source_end = source_start + n
        requested_index0 = source_end - 1 - k0
        if DEBUG:
            print(f"   -> {source_start=} {source_end=} new_requested_index={requested_index0}")
    return requested_index0


def solve(seed: str, start: int, length: int) -> str:
    return "".join(
        seed[get_orig_position0(len(seed), (start - 1) + OFFSET + i)]
        for i in range(length)
    )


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
