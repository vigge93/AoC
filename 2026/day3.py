#!/bin/pypy3
import time
from argparse import ArgumentParser, BooleanOptionalAction
from math import sqrt

from tqdm import tqdm

day = 3
part_1_example_answer: int | None = 30
part_2_example_answer: int | None = 196

Data = list[tuple[int, int]]


def get_dist(p1: tuple[int, int], p2: tuple[int, int]):
    return sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def part_1(data: Data):
    n_squares = 0
    found_squares: set[frozenset[tuple[int, int]]] = set()
    max_x = max([x for (x, _) in data])
    for tree_x, tree_y in data:
        for x in range(tree_x + 1, max_x + 1):
            if (x, tree_y) in data:
                side_len = x - tree_x
                t2 = (x, tree_y)
                t3 = (tree_x, tree_y + side_len)
                t4 = (x, tree_y + side_len)
                if t3 in data and t4 in data:
                    square = frozenset({(tree_x, tree_y), t2, t3, t4})
                    if square not in found_squares:
                        found_squares.add(square)
                        n_squares += 1
    return n_squares


def part_2(data: Data):
    n_squares = 0
    found_squares: set[frozenset[tuple[int, int]]] = set()
    max_x = max([x for (x, _) in data])
    max_y = max([x for (x, _) in data])
    for tree_x, tree_y in tqdm(data):
        for x in range(tree_x, max_x + 1):
            for y in range(tree_y, max_y + 1):
                if tree_x == x and tree_y == y:
                    continue
                if (x, y) in data:
                    side_len_x = x - tree_x
                    side_len_y = y - tree_y
                    t2 = (x, y)
                    t3 = (tree_x + side_len_y, tree_y - side_len_x)
                    t4 = (x + side_len_y, y - side_len_x)
                    if t3 in data and t4 in data:
                        square = frozenset({(tree_x, tree_y), t2, t3, t4})
                        if square not in found_squares:
                            found_squares.add(square)
                            n_squares += 1
    return n_squares


def parse_data(file: str):
    data: Data = []
    with open(file, "r") as f:
        for y, line in enumerate(f):
            for x, cell in enumerate(line.strip()):
                if cell == "#":
                    data.append((x, y))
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
