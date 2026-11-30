#!/bin/python
import json
import time
import re

day = 12

def recurse_json(obj):
    s = 0
    if isinstance(obj, int):
        return obj
    
    elif isinstance(obj, dict):
        for val in obj:
            if obj[val] == "red":
                s = 0
                break
            s += recurse_json(obj[val])
    elif isinstance(obj, list):
        for val in obj:
            s += recurse_json(val)
    return s

def part_1(data):
    numbers_pattern = re.compile(r"(-?\d+)")
    s = 0
    for n in numbers_pattern.findall(data):
        s += int(n)
    return s


def part_2(data):
    obj = json.loads(data)
    s = recurse_json(obj)
    return s
    


def parse_data():
    with open(f"day{day}.txt", "r") as f:
        data = f.read().strip()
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
