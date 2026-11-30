#!/bin/pypy3
import time

import re

day = 11


def increment_pass(password: str):
    password = list(password)
    wrap = False
    i = -1
    next_char = chr(ord(password[i]) + 1)
    if next_char > 'z':
        next_char = chr(ord('a') + ord(next_char) - ord('z') - 1)
        password[i-1] = chr(ord(password[i-1]) + 1)
        wrap = True
    password[i] = next_char
    i = -2
    while wrap:
        wrap = False
        if password[i] > 'z':
            password[i] = chr(ord('a') + ord(password[i]) - ord('z') - 1)
            password[i-1] = chr(ord(password[i-1]) + 1)
            i -= 1
            wrap = True
    return "".join(password)

def part_1(data):
    invalid_letters = {"i", "o", "l"}
    valid = False
    double_letters = re.compile(r"(?:(\w)\1)")
    invalid_letters = re.compile(r"[iol]")
    while not valid:
        valid = True
        data = increment_pass(data)
        if invalid_letters.search(data):
            valid = False
            continue
        pairs = set()
        for pair in double_letters.findall(data):
            pairs.add(pair)
        if len(pairs) < 2:
            valid = False
            continue
        r_found = False
        for i in range(len(data) - 2):
            a, b, c = ord(data[i]), ord(data[i+1]), ord(data[i+2])
            if b - a == 1 and c - b == 1:
                r_found = True
                break
        if not r_found:
            valid = False
    return data
            


def part_2(data):
    return part_1(data)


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
    p2 = part_2(p1)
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
