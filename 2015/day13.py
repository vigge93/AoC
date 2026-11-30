#!/bin/python
import time
from itertools import permutations

day = 13


def part_1(data):
    first = data["persons"].pop()
    print(first)
    max_happiness = 0
    for seating in permutations(data["persons"]):
        seating = [first] + list(seating)
        happiness = 0
        for i in range(len(seating)):
            left_i = i - 1
            right_i = (i + 1) % len(seating)
            left = data["happiness"][(seating[i], seating[left_i])]
            right = data["happiness"][(seating[i], seating[right_i])]
            happiness += left + right
        max_happiness = max(happiness, max_happiness)
    data["persons"].add(first)
    return max_happiness

def part_2(data):
    for person in data["persons"]:
        data["happiness"][("you", person)] = 0
        data["happiness"][(person, "you")]  = 0
    data["persons"].add("you")
    return part_1(data)


def parse_data():
    data = {
        "persons": set(),
        "happiness": {}
    }
    with open(f"day{day}.txt", "r") as f:
        for line in f:
            info = line.strip().split()
            p1 = info[0]
            happiness = int(info[3])
            if info[2] == "lose":
                happiness = -happiness
            p2 = info[-1][:-1]
            data["happiness"][(p1, p2)] = happiness
            data["persons"].add(p1)
            data["persons"].add(p2)
    return data


if __name__ == "__main__":
    start_time = time.perf_counter_ns()
    data = parse_data()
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
