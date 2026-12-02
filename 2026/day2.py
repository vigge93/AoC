#!../venv/bin/python
import time
from argparse import ArgumentParser, BooleanOptionalAction
from functools import cache
from itertools import pairwise

day = 2
part_1_example_answer: int | None = 30
part_2_example_answer: int | None = 103

Data = str

waypoints = ("r", "o", "y", "g", "b", "v")


@cache
def get_distance(fr: str, to: str):
    if fr == to:
        return len(waypoints)
    fr_index = waypoints.index(fr)
    to_index = waypoints.index(to)
    return (to_index - fr_index) % len(waypoints)


def part_1(data: Data):
    d = list(data)
    d.insert(0, "r")
    dist = 0
    for fr, to in pairwise(d):
        dist += get_distance(fr, to)
    return dist


def part_2(data: Data):
    sort_order = {
        "r": 1,
        "v": 2,
        "b": 3,
        "g": 4,
        "y": 5,
        "o": 6,
    }
    d = sorted(data, key=lambda i: sort_order[i])
    d.insert(0, "r")
    dist = 0
    for fr, to in pairwise(d):
        dist += get_distance(fr, to)
    return dist


def parse_data(file: str):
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
