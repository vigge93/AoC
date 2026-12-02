#!../venv/bin/python
import time
from argparse import ArgumentParser, BooleanOptionalAction
from collections import defaultdict

day = 1
part_1_example_answer: int | None = 186276
part_2_example_answer: int | None = 193050


Data = list[int]


def part_1_and_2(data: Data):
    counts: dict[int, int] = defaultdict(int)
    for part in data:
        counts[part] += 1
    sorted_parts = sorted(counts, key=lambda k: counts[k])
    s1 = sorted_parts[-1] * sorted_parts[-2] * sorted_parts[-3]
    s2 = sorted_parts[0] * sorted_parts[1] * sorted_parts[2]
    return s1, s2


def parse_data(file: str):
    data: Data = []
    with open(file, "r") as f:
        for line in f:
            data.append(int(line))
    return data


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--test", action=BooleanOptionalAction, default=False)

    args = parser.parse_args()

    if args.test:
        if part_1_example_answer is not None:  # type: ignore
            data = parse_data(f"day{day}.xexample-1.txt")
            p1, _ = part_1_and_2(data)
            if p1 != part_1_example_answer:
                print(
                    f"Wrong answer to part 1: answer: {p1}, expected: {part_1_example_answer}"
                )
            else:
                print("Example part 1 passed!")
        if part_2_example_answer is not None:  # type: ignore
            data = parse_data(f"day{day}.xexample-2.txt")
            _, p2 = part_1_and_2(data)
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
        p1, p2 = part_1_and_2(data)
        end_time = time.perf_counter_ns()
        print(
            f"""=== Day {day:02} ===\n"""
            f"""  · Loading data\n"""
            f"""  · Elapsed: {(data_time - start_time)/10**6:.3f} ms\n\n"""
            f"""  · Part 1: {p1}\n"""
            f"""  · Elapsed: {(end_time - data_time)/10**6:.3f} ms\n\n"""
            f"""  · Part 2: {p2}\n"""
            f"""  · Elapsed: 0 ms\n\n"""
            f"""  · Total elapsed: {(end_time - start_time)/10**6:.3f} ms"""
        )
