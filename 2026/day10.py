#!../venv/bin/python3
import cProfile
from collections import deque
from heapq import heapify, heappop, heappush
import time
from argparse import ArgumentParser, BooleanOptionalAction
from typing import TypedDict

day = 10
part_1_example_answer: int | None = 48384
part_2_example_answer: int | None = 11424

Pos = tuple[int, int]

class DataDict(TypedDict):
    robots: set[Pos]
    crystals: set[Pos]
    shelters: set[Pos]
    paths: set[Pos]

Data = list[DataDict]

DIRECTIONS = [(1, 0), (0, -1), (0, 1), (-1, 0)]

def is_valid(matrix: DataDict, p: Pos):
    return p in matrix["paths"] or p in matrix["shelters"]

def is_shelter(matrix: DataDict, p: Pos):
    return p in matrix["shelters"]

def is_robot(matrix: DataDict, p: Pos):
    return p in matrix["robots"]

def bfs_part_1(matrix: DataDict, start: Pos):
    visited: set[Pos] = set()
    queue = deque([(start, 0)])
    while queue:
        (row, col), steps = queue.popleft()
        for dr, dc in DIRECTIONS:
            new_p = row + dr, col + dc
            if is_shelter(matrix, new_p):
                return steps + 1
            if is_valid(matrix, new_p) and new_p not in visited:
                visited.add(new_p)
                queue.append((new_p, steps + 1))
    return 0

def reverse_floodfill(matrix: DataDict, start: Pos):
    visited: dict[Pos, int] = {start: 0}
    queue = deque([(start, 0)])
    while queue:
        (row, col), steps = queue.popleft()
        for dr, dc in DIRECTIONS:
            new_p = row + dr, col + dc
            if new_p in visited:
                continue
            if is_robot(matrix, new_p) or is_valid(matrix, new_p):
                visited[new_p] = steps + 1
                queue.append((new_p, steps + 1))
    return visited

def h(distances: dict[Pos, int], state: frozenset[Pos]):
    return max(map(lambda r: distances[r], state))

def goal_reached(matrix: DataDict, state: frozenset[Pos]):
    for robot in state:
        if robot not in matrix["shelters"]:
            return False
    return True


def a_star(matrix: DataDict, start: set[Pos], distances: dict[Pos, int]):
    fstart = frozenset(start)
    g_score = {fstart: 0}
    f_score = {fstart: h(distances, fstart)}
    f_score_open_set_heap = [(f_score[fstart], fstart)]
    open_set = {fstart}

    while open_set:
        _, current = heappop(f_score_open_set_heap)
        if goal_reached(matrix, current):
            return g_score[current]

        open_set.remove(current)

        for dx, dy in DIRECTIONS:
            next_robots: set[Pos] = set()
            for robot in current:
                x, y = robot
                new_p = x + dx, y + dy
                if is_valid(matrix, new_p):
                    next_robots.add(new_p)
                else:
                    next_robots.add(robot)

            f_next_robots = frozenset(next_robots)
            tentative_g_score = g_score[current] + 1
            if f_next_robots not in g_score or tentative_g_score < g_score[f_next_robots]:
                g_score[f_next_robots] = tentative_g_score
                f_score[f_next_robots] = tentative_g_score + h(distances, f_next_robots)
                if f_next_robots not in open_set:
                    open_set.add(f_next_robots)
                else:
                    f_score_open_set_heap = list(filter(lambda r: r[1] != f_next_robots, f_score_open_set_heap))
                    heapify(f_score_open_set_heap)
                heappush(f_score_open_set_heap, (f_score[f_next_robots], f_next_robots))
                

    return 0


def part_1(data: Data):
    res = 1
    for area in data:
        s = 0
        for robot in area["robots"]:
            s += bfs_part_1(area, robot)
        res *= s
    return res

def work(area: DataDict):
    distances: dict[Pos, int] = {}
    for shelter in area["shelters"]:
        distances.update(reverse_floodfill(area, shelter))
    s = a_star(area, area["robots"], distances)
    print(s)
    return s

def part_2(data: Data):
    res = 1
    # area = data[0]
    for area in data:
        distances: dict[Pos, int] = {}
        for shelter in area["shelters"]:
            distances.update(reverse_floodfill(area, shelter))
        s = a_star(area, area["robots"], distances)
        print(s)
        res *= s
    
    return res


def parse_data(file: str):
    data: Data = []
    d: DataDict =  {
        "robots": set(),
        "crystals": set(),
        "shelters": set(),
        "paths": set(),
    }
    y = 0
    with open(file, "r") as f:
        for line in f:
            if not line.strip():
                data.append(d)
                d =  {
                    "robots": set(),
                    "crystals": set(),
                    "shelters": set(),
                    "paths": set(),
                }
                y = 0
                continue
            for x, c in enumerate(line):
                if c == ".":
                    d["paths"].add((x, y))
                elif c == "#":
                    d["crystals"].add((x, y))
                elif c == "@":
                    d["paths"].add((x, y))
                    d["robots"].add((x, y))
                elif c == "S":
                    d["shelters"].add((x, y))
            y += 1
        data.append(d)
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
        # cProfile.run("part_2(data)")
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
