#!../venv/bin/python
import time
from argparse import ArgumentParser, BooleanOptionalAction
from collections import defaultdict
from functools import reduce

day = 6
part_1_example_answer: int | None = 6
part_2_example_answer: tuple[int, int] | None = (12, 22)


Data = set[frozenset[int]]


def part_1(data: Data):
    light_edges: dict[int, int] = defaultdict(int)
    l_conn: dict[int, set[int]] = defaultdict(set)
    for l1, l2 in data:
        l_conn[l1].add(l2)
        l_conn[l2].add(l1)
        light_edges[l1] += 1
        light_edges[l2] += 1

    while len(light_edges) > 1:
        corner = 0
        for l, c in light_edges.items():
            if c == 2:
                corner = l

        visited: set[int] = {corner}
        current = corner
        while True:
            conn_found = False
            for connection in l_conn[current]:
                if connection in visited:
                    continue
                if light_edges[connection] < 4:
                    visited.add(connection)
                    current = connection
                    conn_found = True
            if not conn_found:
                break
        for v in visited:
            for c in l_conn[v]:
                l_conn[c].remove(v)
                light_edges[c] -= 1
            del light_edges[v]
            del l_conn[v]
    for k in light_edges:
        return k


def part_2(data: Data):
    if args.test:
        target_l = 7
        anchors = {
            1: (11, 20),
            2: (10, 22),
            3: (12, 20),
        }
    else:
        target_l = 2026
        anchors = {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35),
        }

    light_edges: dict[int, int] = defaultdict(int)
    l_conn: dict[int, set[int]] = defaultdict(set)
    for l1, l2 in data:
        l_conn[l1].add(l2)
        l_conn[l2].add(l1)
        light_edges[l1] += 1
        light_edges[l2] += 1

    corner = 0
    for l, c in light_edges.items():
        if c == 2:
            corner = l

    corner = 0
    for l, c in light_edges.items():
        if c == 2:
            corner = l

    candidates: list[tuple[int, tuple[int, int]]] = [(corner, (0, 0))]
    adjacent_coords: dict[tuple[int, int], set[int]] = defaultdict(set)
    visited: dict[int, tuple[int, int]] = {}
    visited_coords: set[tuple[int, int]] = {(0, 0)}
    while candidates:
        current, current_coord = candidates.pop(0)
        visited[current] = current_coord
        adjacent_coords[(current_coord[0] + 1, current_coord[1])].add(current)
        adjacent_coords[(current_coord[0], current_coord[1] + 1)].add(current)

        for connection in l_conn[current]:
            if connection in visited or connection in map(lambda x: x[0], candidates):
                continue

            pot_coords = [
                (current_coord[0] + 1, current_coord[1]),
                (current_coord[0], current_coord[1] + 1),
            ]
            overlap: list[set[tuple[int, int]]] = []
            for r_conn in l_conn[connection]:
                if r_conn in visited:
                    r_conn_pot_coords = {
                        (visited[r_conn][0] + 1, visited[r_conn][1]),
                        (visited[r_conn][0], visited[r_conn][1] + 1),
                    }
                    overlap.append(r_conn_pot_coords)
                if r_conn in map(lambda x: x[0], candidates):
                    c = list(filter(lambda x: x[0] == r_conn, candidates))[0]
                    r_conn_pot_coords = {(c[1][0] + 1, c[1][1]), (c[1][0], c[1][1] + 1)}
                    overlap.append(r_conn_pot_coords)
            overlap_coord = reduce(lambda prev, curr: prev & curr, overlap)
            if len(overlap_coord) == 1:
                pot_coord = overlap_coord.pop()
            else:
                for i in range(len(pot_coords) - 1, -1, -1):
                    if pot_coords[i] in visited_coords:
                        del pot_coords[i]
                        continue
                    for n in adjacent_coords[pot_coords[i]]:
                        if n not in l_conn[connection]:
                            del pot_coords[i]
                            break
                pot_coord = pot_coords[0]

            candidates.append((connection, pot_coord))
            visited_coords.add(pot_coord)
    grid = visited
    p1_orig_coords = grid[1]
    p2_orig_coords = grid[2]
    p3_orig_coords = grid[3]
    target_orig_coords = grid[target_l]
    for flip_x in (False, True):
        for flip_y in (False, True):
            for rotation in range(4):
                p1_translated = p1_orig_coords
                p2_translated = p2_orig_coords
                p3_translated = p3_orig_coords
                target_translated = target_orig_coords
                if flip_x:
                    p1_translated = (-p1_translated[0], p1_translated[1])
                    p2_translated = (-p2_translated[0], p2_translated[1])
                    p3_translated = (-p3_translated[0], p3_translated[1])
                    target_translated = (-target_translated[0], target_translated[1])
                if flip_y:
                    p1_translated = (p1_translated[0], -p1_translated[1])
                    p2_translated = (p2_translated[0], -p2_translated[1])
                    p3_translated = (p3_translated[0], -p3_translated[1])
                    target_translated = (target_translated[0], -target_translated[1])
                for _ in range(rotation):
                    p1_translated = (-p1_translated[1], p1_translated[0])
                    p2_translated = (-p2_translated[1], p2_translated[0])
                    p3_translated = (-p3_translated[1], p3_translated[0])
                    target_translated = (-target_translated[1], target_translated[0])

                p1_target = anchors[1]
                dx = p1_target[0] - p1_translated[0]
                dy = p1_target[1] - p1_translated[1]
                p2_translated = (p2_translated[0] + dx, p2_translated[1] + dy)
                p3_translated = (p3_translated[0] + dx, p3_translated[1] + dy)
                target_translated = (
                    target_translated[0] + dx,
                    target_translated[1] + dy,
                )
                if p2_translated == anchors[2] and p3_translated == anchors[3]:
                    return target_translated


def parse_data(file: str):
    data: Data = set()
    with open(file, "r") as f:
        for line in f:
            light, connections = line.strip().split("-")
            connections = connections.split(",")
            for connection in connections:
                data.add(frozenset({int(light), int(connection)}))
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
