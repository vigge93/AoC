#!/bin/pypy3
#!../venv/bin/python
from dataclasses import dataclass
from enum import Enum, auto
import time
from argparse import ArgumentParser, BooleanOptionalAction
from typing import Callable

day = 11
part_1_example_answer: int | None = 3545
part_2_example_answer: int | None = 40

class Comp(Enum):
    LT = auto()
    GT = auto()

class InstType(Enum):
    ACC_LHS = auto()
    ACC_RHS = auto()

@dataclass
class Condition:
    comp: Comp
    val: int

@dataclass
class Instruction:
    inst_type: InstType
    val: int
    condition: Condition | None = None

Data = list[Instruction]


def part_1(data: Data):
    acc = 2026
    funcs: list[Callable[[int], int]] = []
    for inst in data:
        if inst.condition is None:
            if inst.inst_type == InstType.ACC_LHS:
                funcs.append(lambda x, val=inst.val: x + val)
            else:
                funcs.append(lambda x, val=inst.val: val - x)
        else:
            if inst.condition.comp == Comp.LT:
                if inst.inst_type == InstType.ACC_LHS:
                    funcs.append(lambda x, val=inst.val, comp_val=inst.condition.val: x + val if x < comp_val else x)
                else:
                    funcs.append(lambda x, val=inst.val, comp_val=inst.condition.val: val - x if x < comp_val else x)
            else:
                if inst.inst_type == InstType.ACC_LHS:
                    funcs.append(lambda x, val=inst.val, comp_val=inst.condition.val: x + val if x > comp_val else x)
                else:
                    funcs.append(lambda x, val=inst.val, comp_val=inst.condition.val: val - x if x > comp_val else x)

    for func in funcs:
        acc = func(acc)
    return acc

def consolidate_ranges(ranges: list[tuple[int, int]]):
    new_ranges: list[tuple[int, int]] = []
    for r1_start, r1_end in ranges:
        for r2_idx in range(len(new_ranges) - 1, -1, -1):
            r2_start, r2_end = new_ranges[r2_idx]
            if r1_start >= r2_start and r1_end <= r2_end:
                # r2 covers r1
                continue
            elif r2_start >= r1_start and r2_end <= r1_end:
                # r1 covers r2
                del new_ranges[r2_idx]
            elif r2_start >= r1_start and r2_start <= (r1_end + 1) and r2_end > r1_end:
                # r1,r2,r1,r2
                r1_end = r2_end
                del new_ranges[r2_idx]
            elif r2_end <= r1_end and r2_end >= (r1_start - 1) and r2_start < r1_start:
                # r2,r1,r2,r1
                r1_start = r2_start
                del new_ranges[r2_idx]
        new_ranges.append((r1_start, r1_end))
    return new_ranges


def dfs(instructions: Data, ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    print(len(instructions), len(ranges))
    if not instructions:
        return ranges
    new_ranges: list[tuple[int, int]] = []
    inst = instructions[-1]
    if inst.condition is None:
        if inst.inst_type == InstType.ACC_LHS:
            for range_start, range_end in ranges:
                new_ranges.append((range_start - inst.val, range_end - inst.val))
        else:
            for range_start, range_end in ranges:
                new_ranges.append((inst.val - range_end , inst.val - range_start))
    else:
        if inst.condition.comp == Comp.LT:
            for range_start, range_end in ranges:
                if range_start >= inst.condition.val:
                    # If range does not fulfill condition, it is a noop.
                    new_ranges.append((range_start, range_end))
                elif range_end >= inst.condition.val:
                    # If range partially fulfills the condition,
                    # split it into the part that is a noop
                    # and the part that is interesting.
                    new_ranges.append((inst.condition.val, range_end))
                
                if inst.inst_type == InstType.ACC_LHS:
                    new_range_start = range_start - inst.val
                    new_range_end = range_end - inst.val
                else:
                    new_range_start = inst.val - range_end
                    new_range_end = inst.val - range_start

                # New range needs to start below the condition
                # otherwise it will not be affected by the condition
                if new_range_start >= inst.condition.val:
                    continue
                elif new_range_end >= inst.condition.val:
                    new_range_end = inst.condition.val - 1
                new_ranges.append((new_range_start, new_range_end))
        else: # Comp.GT
            for range_start, range_end in ranges:
                if range_end <= inst.condition.val:
                    # If range does not fulfill condition, it is a noop.
                    new_ranges.append((range_start, range_end))
                elif range_start <= inst.condition.val:
                    # If range partially fulfills the condition,
                    # split it into the part that is a noop
                    # and the part that is interesting.
                    new_ranges.append((range_start, inst.condition.val))
                
                if inst.inst_type == InstType.ACC_LHS:
                    new_range_start = range_start - inst.val
                    new_range_end = range_end - inst.val
                else:
                    new_range_start = inst.val - range_end
                    new_range_end = inst.val - range_start

                # New range needs to start below the condition
                # otherwise it will not be affected by the condition
                if new_range_end <= inst.condition.val:
                    continue
                elif new_range_start <= inst.condition.val:
                    new_range_start = inst.condition.val + 1
                new_ranges.append((new_range_start, new_range_end))

    new_ranges = consolidate_ranges(new_ranges)
    return dfs(instructions[:-1], new_ranges)

def part_2(data: Data):
    ranges = dfs(data, [(2026, 2026)])
    s = 0
    for start, end in ranges:
        s += end - start + 1
    return s


def parse_data(file: str):
    data: Data = []
    with open(file, "r") as f:
        for line in f:
            line = line.removeprefix("acc = ")
            if line.startswith("acc +"):
                t = InstType.ACC_LHS
                line = line.removeprefix("acc + ")
                parts = line.split(" ")
                val = int(parts[0])
                if len(parts) > 1:
                    parts = parts[1:]
                else:
                    parts = []
            else:
                t = InstType.ACC_RHS
                line = line.split(" ")
                val = int(line[0])
                parts = line[3:]
            cond = None
            if len(parts):
                op = parts[2]
                op_val = int(parts[3])
                if op == "<":
                    comp = Comp.LT
                else:
                    comp = Comp.GT
                cond = Condition(comp, op_val)
            data.append(Instruction(t, val, cond))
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
