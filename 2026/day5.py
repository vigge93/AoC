#!../venv/bin/python
from functools import cache
import sys
import time
from argparse import ArgumentParser, BooleanOptionalAction
import re
from typing import Callable

day = 5
part_1_example_answer: int | None = 4268
part_2_example_answer: int | None = 35332647

sys.setrecursionlimit(10000)

Data = str


@cache
def get_op(button: str) -> Callable[[int], int]:
    if button == "bksp":
        return lambda n: n // 10
    elif button == "oct":
        return lambda n: int(oct(n)[2:])
    elif button.startswith("*"):
        d = int(button[1:])
        return lambda n, d=d: n * d
    elif button.startswith("/"):
        d = int(button[1:])
        return lambda n, d=d: n // d
    elif "->" in button:
        a, b = button.split("->")
        return lambda n, a=a, b=b: int(str(n).replace(a, b))
    else:
        a = button
        return lambda n, a=a: int(str(n) + a)


def find_sum_recursive(s: int, buttons: tuple[str], depth: int) -> set[int]:
    if depth == 0:
        return {s}

    sums: set[int] = set()
    new_sums: set[int] = set()

    for button in buttons:
        op = get_op(button)
        sums.add(op(s))

    for sum in sums:
        new_sums.update(find_sum_recursive(sum, buttons, depth - 1))

    return new_sums


def get_max_sum(buttons: list[str]):

    found_sums: set[int] = set()

    def find_max_sum_recursive(s: int):
        sums: set[int] = set()

        for button in buttons:
            op = get_op(button)
            ns = op(s)
            if ns in found_sums:
                pass
            elif ns == s:
                pass
            elif ns >= 10000:
                ns = s
            else:
                sums.add(ns)
            found_sums.add(ns)

        for sum in sums:
            found_sums.update(find_max_sum_recursive(sum))

        return found_sums

    return find_max_sum_recursive


def part_1(data: Data):
    buttons = tuple(re.findall(r"\[(.*?)\]", data))

    sums: set[int] = set()
    sums.update(find_sum_recursive(0, buttons, 1))
    sums.update(find_sum_recursive(0, buttons, 2))
    sums.update(find_sum_recursive(0, buttons, 3))
    s = sum(sums)
    return s


def part_2(data: Data):
    buttons = re.findall(r"\[(.*?)\]", data)
    sums: set[int] = get_max_sum(buttons)(0)
    s = sum(sums)
    return s


def parse_data(file: str):
    data: Data = ""
    with open(file, "r") as f:
        data = f.read().strip()
    return data


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--test", action=BooleanOptionalAction, default=False)

    args = parser.parse_args()

    if args.test:
        if part_1_example_answer is not None:  # type: ignore
            data = parse_data(f"day{day}.xexample-1.txt")
            p1 = part_1(data)
            if p1 != part_1_example_answer:
                print(
                    f"Wrong answer to part 1: answer: {p1}, expected: {part_1_example_answer}"
                )
            else:
                print("Example part 1 passed!")
        if part_2_example_answer is not None:  # type: ignore
            data = parse_data(f"day{day}.xexample-2.txt")
            p2 = part_2(data)
            if p2 != part_2_example_answer:
                print(
                    f"Wrong answer to part 2: answer: {p2}, expected: {part_2_example_answer}"
                )
            else:
                print("Example part 2 passed!")
    else:
        start_time = time.perf_counter_ns()
        data = parse_data(f"day{day}.txt")
        data_time = time.perf_counter_ns()
        p1 = part_1(data)
        p1_time = time.perf_counter_ns()
        p2 = part_2(data)
        end_time = time.perf_counter_ns()
        print(
            f"""=== Day {day:02} ===\n"""
            f"""  · Loading data\n"""
            f"""  · Elapsed: {(data_time - start_time)/10**6:.3f} ms\n\n"""
            f"""  · Part 1: {p1}\n"""
            f"""  · Elapsed: {(p1_time - data_time)/10**6:.3f} ms\n\n"""
            f"""  · Part 2: {p2}\n"""
            f"""  · Elapsed: {(end_time - p1_time)/10**6:.3f} ms\n\n"""
            f"""  · Total elapsed: {(end_time - start_time)/10**6:.3f} ms"""
        )
