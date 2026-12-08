#!../venv/bin/python
from functools import cache
import time
from argparse import ArgumentParser, BooleanOptionalAction
from typing import TypedDict

from tqdm import tqdm

day = 8
part_1_example_answer: str | None = "dceacbed"
part_2_example_answer: str | None = "dceacbed"


class DataDict(TypedDict):
    seed: str
    start: int
    length: int


Data = DataDict


def part_1(data: Data):
    pass_password = data["seed"]

    N = 1
    while len(pass_password) < (data["start"] + data["length"]):
        pass_password += pass_password[N - 1 : 2 * N - 1][::-1]
        N += 1
    return pass_password[data["start"] - 1 : data["start"] - 1 + data["length"]]


@cache
def find_N(include: int, seed_len: int):
    if include <= seed_len:
        return 0
    N = 1
    while True:
        l = N * (N + 1) // 2 + seed_len
        if l >= include:
            break
        N += 1
    return N


def find_c(index: int, seed: str, seed_len: int) -> str:
    if index < seed_len:
        return seed[index]
    N = find_N(index + 1, seed_len)
    range_end = N * (N + 1) // 2 + seed_len - 1
    new_index = (N - 1) + range_end - index
    return find_c(new_index, seed, seed_len)


def part_2(data: Data):
    seed = data["seed"]
    seed_len = len(data["seed"])
    start = data["start"] - 1
    start += 100000000000000

    str = ""
    for s in tqdm(range(start, start + data["length"])):
        str += find_c(s, seed, seed_len)

    return str


def parse_data(file: str):
    data: Data = {"seed": "", "start": 0, "length": 0}
    with open(file, "r") as f:
        seed, start, length = f.readlines()
        data["seed"] = seed.strip().split(": ")[1]
        data["start"] = int(start.strip().split(": ")[1])
        data["length"] = int(length.strip().split(": ")[1])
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
