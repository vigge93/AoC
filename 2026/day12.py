#!/bin/pypy3
from enum import Enum, auto
from functools import cache
from heapq import heappop, heappush
from math import isinf, isqrt
import time
from argparse import ArgumentParser, BooleanOptionalAction
from typing import TypedDict

day = 12
part_1_example_answer: int | None = 19472200

Pos = tuple[int, int]


class DataDict(TypedDict):
    mundane: set[Pos]
    recursive: dict[Pos, str]


Data = dict[str, DataDict]

class Direction(Enum):
    LEFT = auto()
    RIGHT = auto()
    UP = auto()
    DOWN = auto()
    
DIRECTIONS = [(1, 0), (0, -1), (0, 1), (-1, 0)]

dir_map = {
    (-1, 0): Direction.LEFT,
    (1, 0): Direction.RIGHT,
    (0, -1): Direction.UP,
    (0, 1): Direction.DOWN,
}

inverse_dir = {
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP
}

data: Data = {}
side_len: int = 0
side_opening_start: int = 0

@cache
def get_weight(room: str, from_dir: Direction, to_dir: Direction, depth: int):
    if depth == 0:
        return mundane_a_star(data[room]["mundane"], from_dir, to_dir)
    
    else:
        return recurse_a_star(room, from_dir, to_dir, depth)

def get_side(off: int, dir: Direction):
    if dir == Direction.LEFT:
        return (0, off)
    elif dir == Direction.UP:
        return (off, 0)
    elif dir == Direction.DOWN:
        return (off, side_len - 1)
    else:
        return (side_len - 1, off)

def h(current: Pos, end: Pos):
    return abs(end[0] - current[0]) + abs(end[1] - current[1])

def h_m(current: Pos, dir: Direction):
    if dir == Direction.LEFT:
        return current[0]
    elif dir == Direction.UP:
        return current[1]
    elif dir == Direction.DOWN:
        return side_len - 1 - current[1]
    else:
        return side_len - 1 - current[0]

invalid_recursions: set[tuple[str, Direction, Direction]] = set()

def recurse_a_star(room: str, from_dir: Direction, to_dir: Direction, depth: int) -> int | float:
    if (room, from_dir, to_dir) in invalid_recursions:
        return float("inf")

    rec_room = data[room]["recursive"]
    g_score: dict[tuple[Pos, Direction], int | float] = {}
    f_score: dict[tuple[Pos, Direction], int | float] = {}
    f_score_open_set_heap: list[tuple[int | float, tuple[Pos, Direction]]] = []
    open_set: set[tuple[Pos, Direction]] = set()
    
    goal: set[Pos] = set()
    for e in range(side_len):
        end = get_side(e, to_dir)
        goal.add(end)  

    for s in range(side_len):
        start = get_side(s, from_dir)
        g_score[(start, from_dir)] = 0
        f_score[(start, from_dir)] = h_m(start, to_dir)
        heappush(f_score_open_set_heap, (f_score[(start, from_dir)], (start, from_dir)))
        open_set.add((start, from_dir))
    while open_set:
        _, (current) = heappop(f_score_open_set_heap)
        current_pos, current_from = current
        if current_pos in goal:
            distance = g_score[current] + get_weight(rec_room[current_pos], current_from, to_dir, depth-1)
            if not isinf(distance):
                return distance

        open_set.remove(current)

        for dx, dy in DIRECTIONS:
            next_room = current_pos[0] + dx, current_pos[1] + dy
            if next_room not in rec_room:
                continue
            next_to = dir_map[(dx, dy)]
            if next_to == current_from:
                continue
            tentative_g_score = g_score[current] + get_weight(rec_room[current_pos], current_from, next_to , depth - 1) + 1
            if isinf(tentative_g_score):
                continue
            next_from = inverse_dir[next_to]
            next = (next_room, next_from)
            if (
                next not in g_score
                or tentative_g_score < g_score[next]
            ):
                g_score[next] = tentative_g_score
                f_score[next] = tentative_g_score + h_m(next_room, to_dir)
                if next not in open_set:
                    open_set.add(next)
                    heappush(
                        f_score_open_set_heap, (f_score[next], next)
                    )
    invalid_recursions.add((room, from_dir, to_dir))
    return float("inf")

def get_mundane_side(dir: Direction):
    if dir == Direction.LEFT:
        return (0, side_opening_start)
    elif dir == Direction.UP:
        return (side_opening_start, 0)
    elif dir == Direction.DOWN:
        return (side_opening_start, side_len - 1)
    else:
        return (side_len - 1, side_opening_start)

def mundane_a_star(room: set[Pos], from_dir: Direction, to_dir: Direction):
    start = get_mundane_side(from_dir)
    end = get_mundane_side(to_dir)
    g_score = {start: 0}
    f_score = {start: h(start, end)}
    f_score_open_set_heap = [(f_score[start], start)]
    open_set = {start}

    while open_set:
        _, current = heappop(f_score_open_set_heap)
        if current == end:
            return g_score[current]

        open_set.remove(current)

        for dx, dy in DIRECTIONS:
            next = current[0] + dx, current[1] + dy
            if next not in room:
                continue
            tentative_g_score = g_score[current] + 1
            if (
                next not in g_score
                or tentative_g_score < g_score[next]
            ):
                g_score[next] = tentative_g_score
                f_score[next] = tentative_g_score + h(next, end)
                if next not in open_set:
                    open_set.add(next)
                    heappush(
                        f_score_open_set_heap, (f_score[next], next)
                    )
    
    return float("inf")
    

def part_1(data: Data):
    global side_opening_start
    global side_len
    start = "T"
    side_len = isqrt(len(data["T"]["recursive"]))
    side_opening_start = (side_len // 2)
    return recurse_a_star(start, Direction.LEFT, Direction.RIGHT, 9)



def parse_data(file: str):
    with open(file, "r") as f:
        inp = f.read()
        rooms = inp.split("\n\n\n")
        for room in rooms:
            name, recursive, mundane = room.split("\n\n")
            name = name.split('"')[1]
            recursive_room: dict[Pos, str] = {}
            mundane_room: set[Pos] = set()
            for y, row in enumerate(recursive.split("\n")):
                for x, col in enumerate(row):
                    recursive_room[(x, y)] = col
                
            for y, row in enumerate(mundane.split("\n")):
                for x, col in enumerate(row):
                    if col == ".":
                        mundane_room.add((x, y))
            data[name] = {
                "mundane": mundane_room,
                "recursive": recursive_room
            }
                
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
    else:
        start_time = time.perf_counter_ns()
        data = parse_data(f"day{day}.txt")
        data_time = time.perf_counter_ns()
        p1 = part_1(data)
        end_time = time.perf_counter_ns()
        print(
            f"""=== Day {day:02} ===\n"""
            f"""  · Loading data\n"""
            f"""  · Elapsed: {(data_time - start_time)/10**6:.3f} ms\n\n"""
            f"""  · Part 1: {p1}\n"""
            f"""  · Elapsed: {(end_time - data_time)/10**6:.3f} ms\n\n"""
            f"""  · Total elapsed: {(end_time - start_time)/10**6:.3f} ms"""
        )
