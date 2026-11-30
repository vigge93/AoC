#!/bin/python
import time

day = 14


def part_1(data: list[tuple[str, int, int, int]]):
    max_d = 0
    tot_time = 2503
    for _, speed, speed_t, rest_t in data:
        interval_t = speed_t + rest_t
        interval_dist = speed*speed_t
        tot_dist = 0
        n_intervals = tot_time // interval_t
        tot_dist = interval_dist * n_intervals
        r_dist = min(tot_time % interval_t, speed_t)*speed
        tot_dist += r_dist
        max_d = max(max_d, tot_dist)
    return max_d



def part_2(data):
    tot_time = 2503
    distances = {}
    scores = {}

    for name, speed, speed_t, rest_t in data:
        distances[name] = 0
        scores[name] = 0

    for t in range(1, tot_time + 1):
        for name, speed, speed_t, rest_t in data:
            interval_t = speed_t + rest_t
            interval_dist = speed*speed_t
            tot_dist = 0
            n_intervals = t // interval_t
            tot_dist = interval_dist * n_intervals
            r_dist = min(t % interval_t, speed_t)*speed
            tot_dist += r_dist
            distances[name] = tot_dist
        max_dist = max(distances.values())
        for r in distances:
            if distances[r] == max_dist:
                scores[r] += 1
    return scores[max(scores, key=scores.get)]


def parse_data():
    data = []
    with open(f"day{day}.txt", "r") as f:
        for line in f:
            d = line.strip().split()
            name = d[0]
            speed = int(d[3])
            speed_t = int(d[6])
            rest_t = int(d[13])
            data.append((name, speed, speed_t, rest_t))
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
