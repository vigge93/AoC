#!../venv/bin/python
import re
import time
from argparse import ArgumentParser, BooleanOptionalAction
from collections import defaultdict
from dataclasses import dataclass
from enum import Enum, auto
from functools import cache

from z3 import ArithRef, Real, Solver, sat

day = 7
part_1_example_answer: tuple[int, int] | None = (10185, 13797)
part_2_example_answer: int | None = None


class LocationType(Enum):
    ABSOLUTE = auto()
    RELATIVE = auto()
    BETWEEN = auto()
    CORNER_BETWEEN = auto()
    BETWEEN_WITH_OFFSET = auto()


@dataclass(frozen=True, eq=True)
class Location:
    type: LocationType
    label: str
    x: int | None = None
    y: int | None = None
    ref1: str | None = None
    ref2: str | None = None


Data = dict[str, list[Location]]


def get_coord_factory(locations: dict[str, list[Location]]):
    visited: set[Location] = set()

    @cache
    def get_coord(l_str: str) -> tuple[int, int] | tuple[None, None]:
        for l in locations[l_str]:
            if l in visited:
                continue
            visited.add(l)
            if l.type == LocationType.ABSOLUTE:
                assert l.x is not None
                assert l.y is not None
                visited.remove(l)
                return (l.x, l.y)
            elif l.type == LocationType.RELATIVE:
                assert l.ref1 is not None
                assert l.x is not None
                assert l.y is not None
                rel_x, rel_y = get_coord(l.ref1)
                visited.remove(l)
                if rel_x is None or rel_y is None:
                    continue
                return (l.x + rel_x, l.y + rel_y)
            elif l.type == LocationType.BETWEEN:
                assert l.ref1 is not None
                assert l.ref2 is not None
                rel1_x, rel1_y = get_coord(l.ref1)
                if rel1_x is None or rel1_y is None:
                    visited.remove(l)
                    continue
                rel2_x, rel2_y = get_coord(l.ref2)
                visited.remove(l)
                if rel2_x is None or rel2_y is None:
                    continue
                return ((rel1_x + rel2_x) // 2, (rel1_y + rel2_y) // 2)
            elif l.type == LocationType.CORNER_BETWEEN:
                assert l.ref1 is not None
                assert l.ref2 is not None
                middle_x, middle_y = get_coord(l.ref1)
                rel2_x, rel2_y = get_coord(l.ref2)
                visited.remove(l)
                if (
                    middle_x is None
                    or middle_y is None
                    or rel2_x is None
                    or rel2_y is None
                ):
                    continue
                if rel2_x >= middle_x:
                    x = middle_x - (rel2_x - middle_x)
                else:
                    x = middle_x + (middle_x - rel2_x)
                if rel2_y >= middle_y:
                    y = middle_y - (rel2_y - middle_y)
                else:
                    y = middle_y + (middle_y - rel2_y)
                return (x, y)
            visited.remove(l)
        return None, None

    return get_coord


def part_1(data: Data):
    get_coord = get_coord_factory(data)
    return get_coord("SHOVEL")


def get_relevant_data(data: Data):
    visited: set[str] = set()

    def grd(curr: str):
        if curr in visited:
            return

        visited.add(curr)
        for l in data[curr]:
            if l.ref1 is not None:
                grd(l.ref1)
            if l.ref2 is not None:
                grd(l.ref2)

    grd("X")
    new_data: Data = {}
    for k in data:
        if k in visited:
            new_data[k] = data[k]
    return new_data


def part_2(data: Data):
    data = get_relevant_data(data)
    symbols: dict[str, dict[str, ArithRef]] = defaultdict(dict)
    for k in data:
        symbols[k]["x"] = Real(f"{k}_x")
        symbols[k]["y"] = Real(f"{k}_y")

    solver = Solver()

    for k in data:
        for loc in data[k]:
            if loc.type == LocationType.ABSOLUTE:
                solver.add(symbols[k]["x"] == loc.x)
                solver.add(symbols[k]["y"] == loc.y)
            elif loc.type == LocationType.RELATIVE:
                assert loc.ref1 is not None
                if loc.ref1 not in symbols:
                    symbols[loc.ref1]["x"] = Real(f"{loc.ref1}_x")
                    symbols[loc.ref1]["y"] = Real(f"{loc.ref1}_y")
                solver.add(symbols[k]["x"] - symbols[loc.ref1]["x"] == loc.x)
                solver.add(symbols[k]["y"] - symbols[loc.ref1]["y"] == loc.y)
            elif loc.type == LocationType.BETWEEN:
                assert loc.ref1 is not None
                assert loc.ref2 is not None
                if loc.ref1 not in symbols:
                    symbols[loc.ref1]["x"] = Real(f"{loc.ref1}_x")
                    symbols[loc.ref1]["y"] = Real(f"{loc.ref1}_y")
                if loc.ref2 not in symbols:
                    symbols[loc.ref2]["x"] = Real(f"{loc.ref2}_x")
                    symbols[loc.ref2]["y"] = Real(f"{loc.ref2}_y")
                solver.add(
                    symbols[k]["x"]
                    == symbols[loc.ref1]["x"] / 2 + symbols[loc.ref2]["x"] / 2
                )
                solver.add(
                    symbols[k]["y"]
                    == symbols[loc.ref1]["y"] / 2 + symbols[loc.ref2]["y"] / 2
                )

    if solver.check() == sat:
        model = solver.model()
        x = model[symbols["X"]["x"]]
        y = model[symbols["X"]["y"]]

    return x, y


def parse_data(file: str):
    data: Data = defaultdict(list)
    with open(file, "r") as f:
        for line in f:
            if match := re.fullmatch(r"(\w+) is at (\d+),(\d+)", line.strip()):
                label, x, y = match.groups()
                location = Location(LocationType.ABSOLUTE, label, int(x), int(y))
                data[location.label].append(location)
            elif match := re.fullmatch(
                r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line.strip()
            ):
                label, x, y, ref1 = match.groups()
                location1 = Location(LocationType.RELATIVE, label, int(x), int(y), ref1)
                location2 = Location(
                    LocationType.RELATIVE, ref1, -int(x), -int(y), label
                )
                data[location1.label].append(location1)
                data[location2.label].append(location2)
            elif match := re.fullmatch(
                r"(\w+) is between (\w+) and (\w+)", line.strip()
            ):
                label, ref1, ref2 = match.groups()
                location1 = Location(LocationType.BETWEEN, label, ref1=ref1, ref2=ref2)
                data[location1.label].append(location1)
                location2 = Location(
                    LocationType.CORNER_BETWEEN, ref1, ref1=label, ref2=ref2
                )
                location3 = Location(
                    LocationType.CORNER_BETWEEN, ref2, ref1=label, ref2=ref1
                )
                data[location2.label].append(location2)
                data[location3.label].append(location3)
            else:
                raise RuntimeError("Unknown location")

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
