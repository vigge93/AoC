#!/bin/pypy3
from enum import Enum, IntEnum, auto
from functools import cache
import time
from argparse import ArgumentParser, BooleanOptionalAction
from typing import Literal, TypeVar

day = 9
part_1_example_answer: int | None = 290521
part_2_example_answer: int | None = 662985


KT = TypeVar("KT")
VT = TypeVar("VT")

class DeducedDict(dict[KT,VT]):

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._print = True

    def __setitem__(self, key: KT, value: VT, /):
        super().__setitem__(key, value)
        self.print_deduced()

    def __delitem__(self, key: KT, /):
        super().__delitem__(key)
        self.print_deduced()

    def copy(self):
        new = DeducedDict(self)
        new._print = self._print
        return new

    def disable_print(self):
        self._print = False

    def enable_print(self):
        self._print = True

    def print_deduced(self):
        if not self._print:
            return
        max_x = max([x for (x, _) in self]) + 1
        max_y = max([y for (_, y) in self]) + 1
        print(f"\033[{max_y}A\033[2K", end="")
        for y in range(0, max_y):
            for x in range(0, max_x):
                if (x, y) in self:
                    print(tile_to_str[self[(x, y)]], end="")
                else:
                    print(".", end="")
            print()
        # time.sleep(0.1)


class Tile(IntEnum):
    BLOCKED = 0
    DAMAGED = 1
    VERTICAL = 2
    HORIZONTAL = 3
    RIGHT_BOTTOM = 5
    LEFT_BOTTOM = 7
    RIGHT_TOP = 11
    LEFT_TOP = 13


class Direction(Enum):
    LEFT = auto()
    RIGHT = auto()
    UP = auto()
    DOWN = auto()


off_dir_blocked = {
    (-1, 0): {Tile.LEFT_TOP, Tile.LEFT_BOTTOM, Tile.VERTICAL},
    (1, 0): {Tile.RIGHT_TOP, Tile.RIGHT_BOTTOM, Tile.VERTICAL},
    (0, -1): {Tile.RIGHT_TOP, Tile.LEFT_TOP, Tile.HORIZONTAL},
    (0, 1): {Tile.RIGHT_BOTTOM, Tile.LEFT_BOTTOM, Tile.HORIZONTAL},
}

off_dir_required = {
    (-1, 0): {Tile.LEFT_TOP, Tile.LEFT_BOTTOM, Tile.HORIZONTAL},
    (1, 0): {Tile.RIGHT_TOP, Tile.RIGHT_BOTTOM, Tile.HORIZONTAL},
    (0, -1): {Tile.RIGHT_TOP, Tile.LEFT_TOP, Tile.VERTICAL},
    (0, 1): {Tile.RIGHT_BOTTOM, Tile.LEFT_BOTTOM, Tile.VERTICAL},
}

dir_map = {
    (-1, 0): Direction.LEFT,
    (1, 0): Direction.RIGHT,
    (0, -1): Direction.UP,
    (0, 1): Direction.DOWN,
}

direction_to_blocked = {
    Direction.LEFT: {Tile.LEFT_TOP, Tile.LEFT_BOTTOM, Tile.HORIZONTAL},
    Direction.RIGHT: {Tile.RIGHT_TOP, Tile.RIGHT_BOTTOM, Tile.HORIZONTAL},
    Direction.UP: {Tile.RIGHT_TOP, Tile.LEFT_TOP, Tile.VERTICAL},
    Direction.DOWN: {Tile.RIGHT_BOTTOM, Tile.LEFT_BOTTOM, Tile.VERTICAL},
}

blocked_to_tile = {
    frozenset({Direction.LEFT, Direction.RIGHT}): Tile.VERTICAL,
    frozenset({Direction.UP, Direction.DOWN}): Tile.HORIZONTAL,
    frozenset({Direction.LEFT, Direction.UP}): Tile.RIGHT_BOTTOM,
    frozenset({Direction.LEFT, Direction.DOWN}): Tile.RIGHT_TOP,
    frozenset({Direction.RIGHT, Direction.UP}): Tile.LEFT_BOTTOM,
    frozenset({Direction.RIGHT, Direction.DOWN}): Tile.LEFT_TOP,
}
traces_to_tile = {
    frozenset({Direction.LEFT, Direction.RIGHT}): Tile.HORIZONTAL,
    frozenset({Direction.UP, Direction.DOWN}): Tile.VERTICAL,
    frozenset({Direction.LEFT, Direction.UP}): Tile.LEFT_TOP,
    frozenset({Direction.LEFT, Direction.DOWN}): Tile.LEFT_BOTTOM,
    frozenset({Direction.RIGHT, Direction.UP}): Tile.RIGHT_TOP,
    frozenset({Direction.RIGHT, Direction.DOWN}): Tile.RIGHT_BOTTOM,
}

tile_to_offsets = {
    Tile.VERTICAL: {(0, -1), (0, 1)},
    Tile.HORIZONTAL: {(-1, 0), (1, 0)},
    Tile.LEFT_TOP: {(-1, 0), (0, -1)},
    Tile.LEFT_BOTTOM: {(-1, 0), (0, 1)},
    Tile.RIGHT_TOP: {(1, 0), (0, -1)},
    Tile.RIGHT_BOTTOM: {(1, 0), (0, 1)},
}

tile_to_str = {
    Tile.BLOCKED: "#",
    Tile.LEFT_BOTTOM: "┐",
    Tile.LEFT_TOP: "┘",
    Tile.HORIZONTAL: "─",
    Tile.VERTICAL: "│",
    Tile.RIGHT_TOP: "└",
    Tile.RIGHT_BOTTOM: "┌",
}

Data = DeducedDict[tuple[int, int], Tile]  # DataDict

def get_find_other_end(deduced_tiles: Data):

    @cache
    def find_other_end(p: tuple[int, int], fr: tuple[int, int]):
        local_deduced_tiles = deduced_tiles.copy()
        local_deduced_tiles.disable_print()
        visited = {fr}
        while p in local_deduced_tiles and p not in visited:
            visited.add(p)
            old_p = p
            for offset in tile_to_offsets[local_deduced_tiles[p]]:
                next_p = p[0] + offset[0], p[1] + offset[1]
                if next_p in visited:
                    continue
                p = next_p
                break
            del local_deduced_tiles[old_p]
        if not any(local_deduced_tiles.values()):
            return (-100, -100)
        return p
    return find_other_end

def deduce_uncertain(
    uncertain_tiles: dict[tuple[int, int], set[Tile]], deduced_tiles: Data, avoid_loops: bool=False
):
    deduced_tiles = deduced_tiles.copy()
    deduced = True
    if avoid_loops:
        find_other_end = get_find_other_end(deduced_tiles)
    while deduced:
        deduced = False
        new_uncertain_files: dict[tuple[int, int], set[Tile]] = {}
        for (x, y), candidates in uncertain_tiles.items():
            new_candidates: set[Tile] = candidates
            for off in (-1, 1):
                p_off_x = (off, 0)
                p_off_y = (0, off)
                for off_x, off_y in (p_off_x, p_off_y):
                    p_off = (off_x, off_y)
                    new_p = (x + off_x, y + off_y)
                    if new_p in uncertain_tiles:
                        continue
                    if new_p not in deduced_tiles:
                        new_candidates = (
                            new_candidates - direction_to_blocked[dir_map[p_off]]
                        )
                    elif deduced_tiles[new_p] == Tile.BLOCKED:
                        new_candidates = (
                            new_candidates - direction_to_blocked[dir_map[p_off]]
                        )
                    elif deduced_tiles[new_p] in off_dir_blocked[p_off]:
                        new_candidates = (
                            new_candidates - direction_to_blocked[dir_map[p_off]]
                        )
                    else:
                        new_candidates = new_candidates & off_dir_required[p_off]
                        if avoid_loops:
                            end_x, end_y = find_other_end(new_p, (x, y))
                            dx, dy = end_x - x, end_y - y
                            if dx*dy == 0 and (abs(dx) == 1 or abs(dy) == 1):
                                new_candidates = new_candidates - direction_to_blocked[dir_map[(dx, dy)]]
                                

            if len(new_candidates) == 0:
                return False
            if len(new_candidates) == 1:
                deduced = True
                deduced_tiles[(x, y)] = new_candidates.pop()
            else:
                new_uncertain_files[(x, y)] = new_candidates

        uncertain_tiles = new_uncertain_files

    return uncertain_tiles, deduced_tiles


def part_1(data: Data):
    deduced_tiles: Data = DeducedDict()
    deduced_tiles.disable_print()
    uncertain_tiles: dict[tuple[int, int], set[Tile]] = {}

    for pos, tile in data.items():
        if tile == Tile.DAMAGED:
            uncertain_tiles[pos] = {
                Tile.VERTICAL,
                Tile.HORIZONTAL,
                Tile.RIGHT_BOTTOM,
                Tile.LEFT_BOTTOM,
                Tile.RIGHT_TOP,
                Tile.LEFT_TOP,
            }
        else:
            deduced_tiles[pos] = tile
    deduced_tiles.enable_print()
    res = deduce_uncertain(uncertain_tiles, deduced_tiles)
    if res:
        uncertain_tiles, deduced_tiles = res

    s = 0
    for (x, y), tile in deduced_tiles.items():
        s += tile * (1 + y + x * 1000)
    return s


def detect_loop(deduced_tiles: Data, blocked_tiles: set[tuple[int, int]]):
    candidates: set[tuple[int, int]] = deduced_tiles.keys() - blocked_tiles
    candidates_len = len(candidates)

    while candidates:
        visited: set[tuple[int, int]] = set()
        next_c: tuple[int, int] = candidates.pop()
        start_c = next_c
        visited.add(next_c)
        found_next = True
        explored_both = False
        while found_next:
            found_next = False
            both_in_visited = True

            for offset in tile_to_offsets[deduced_tiles[next_c]]:
                next_p = next_c[0] + offset[0], next_c[1] + offset[1]
                if next_p in visited:
                    continue
                elif next_p not in deduced_tiles:
                    both_in_visited = False
                else:
                    both_in_visited = False
                    found_next = True
                    next_c = next_p
                    if next_c in candidates:
                        candidates.remove(next_c)
                    visited.add(next_c)
                    break
            if both_in_visited:
                return True, len(visited) == candidates_len

            if not found_next and not explored_both:
                explored_both = True
                found_next = True
                next_c = start_c

    return False, False


def deduce_dfs(
    uncertain_tiles: dict[tuple[int, int], set[Tile]],
    deduced_tiles: Data,
    blocked_tiles: set[tuple[int, int]],
) -> Literal[False] | Data:
    if not uncertain_tiles:
        _, full = detect_loop(deduced_tiles, blocked_tiles)
        if full:
            return deduced_tiles
        else:
            return False
    deduced_tiles = deduced_tiles.copy()
    x, y = sorted(uncertain_tiles, key=lambda p: len(uncertain_tiles[p]))[0]
    candidates = uncertain_tiles[(x, y)]
    del uncertain_tiles[(x, y)]
    for c in candidates:
        deduced_tiles[(x, y)] = c
        res = deduce_uncertain(uncertain_tiles, deduced_tiles, avoid_loops=True)
        if not res:
            continue
        new_uncertain, new_deduced = res
        loop, full = detect_loop(new_deduced, blocked_tiles)
        if loop and len(new_uncertain) > 0:
            continue
        deduced = deduce_dfs(new_uncertain, new_deduced, blocked_tiles)
        if not deduced:
            continue
        return deduced

    return False


def part_2(data: Data):
    deduced_tiles: Data = DeducedDict()
    blocked_tiles: set[tuple[int, int]] = set()
    uncertain_tiles: dict[tuple[int, int], set[Tile]] = {}
    deduced_tiles.disable_print()
    for pos, tile in data.items():
        if tile == Tile.DAMAGED:
            uncertain_tiles[pos] = {
                Tile.VERTICAL,
                Tile.HORIZONTAL,
                Tile.RIGHT_BOTTOM,
                Tile.LEFT_BOTTOM,
                Tile.RIGHT_TOP,
                Tile.LEFT_TOP,
            }
        else:
            if tile == Tile.BLOCKED:
                blocked_tiles.add(pos)
            deduced_tiles[pos] = tile
    deduced_tiles.enable_print()
    res = deduce_uncertain(uncertain_tiles, deduced_tiles, avoid_loops=True)
    if res:
        uncertain_tiles, deduced_tiles = res

    res = deduce_dfs(uncertain_tiles, deduced_tiles, blocked_tiles)
    if res:
        deduced_tiles = res

    s = 0
    for (x, y), tile in deduced_tiles.items():
        s += tile * (1 + y + x * 1000)
    return s


def parse_data(file: str):
    data: Data = DeducedDict()
    data.disable_print()
    tile_map = {
        "#": Tile.BLOCKED,
        ".": Tile.DAMAGED,
        "|": Tile.VERTICAL,
        "-": Tile.HORIZONTAL,
        "F": Tile.RIGHT_BOTTOM,
        "7": Tile.LEFT_BOTTOM,
        "L": Tile.RIGHT_TOP,
        "J": Tile.LEFT_TOP,
    }
    with open(file, "r") as f:
        for y, line in enumerate(f):
            for x, tile in enumerate(line.strip()):
                data[(x, y)] = tile_map[tile]
    data.enable_print()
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
        # print(
        #     f"""=== Day {day:02} ===\n"""
        #     f"""  · Loading data\n"""
        #     f"""  · Elapsed: {(data_time - start_time)/10**6:.3f} ms\n\n"""
        #     f"""  · Part 1: {p1}\n"""
        #     f"""  · Elapsed: {(p1_time - data_time)/10**6:.3f} ms\n\n"""
        #     f"""  · Part 2: {p2}\n"""
        #     f"""  · Elapsed: {(end_time - p1_time)/10**6:.3f} ms\n\n"""
        #     f"""  · Total elapsed: {(end_time - start_time)/10**6:.3f} ms"""
        # )
