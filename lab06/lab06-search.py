#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР6. Линейный, бинарный и интерполяционный поиск. Вариант 6."""
from __future__ import annotations

import argparse
import bisect
import csv
import math
import random
import statistics
import time
from pathlib import Path


def linear_search(a: list[int], key: int) -> tuple[int, int]:
    """Вернуть индекс первого совпадения и число сравнений ключей."""
    comparisons = 0
    for index, value in enumerate(a):
        comparisons += 1
        if value == key:
            return index, comparisons
    return -1, comparisons


def binary_search(a: list[int], key: int) -> tuple[int, int]:
    """Нижняя граница в полуинтервале [lo, hi); возвращается первое вхождение."""
    lo, hi, comparisons = 0, len(a), 0
    while lo < hi:
        mid = lo + (hi - lo) // 2
        comparisons += 1
        if a[mid] < key:
            lo = mid + 1
        else:
            hi = mid
    if lo < len(a):
        comparisons += 1
        if a[lo] == key:
            return lo, comparisons
    return -1, comparisons


def interpolation_search(a: list[int], key: int) -> tuple[int, int]:
    """Интерполяционный зонд, с проверкой границ и одинаковых концов."""
    lo, hi, comparisons = 0, len(a) - 1, 0
    while lo <= hi:
        comparisons += 1
        if key < a[lo]:
            return -1, comparisons
        comparisons += 1
        if key > a[hi]:
            return -1, comparisons
        comparisons += 1
        if a[lo] == a[hi]:
            comparisons += 1
            return (lo, comparisons) if a[lo] == key else (-1, comparisons)

        position = lo + (key - a[lo]) * (hi - lo) // (a[hi] - a[lo])
        position = max(lo, min(position, hi))
        comparisons += 1
        if a[position] == key:
            return position, comparisons
        comparisons += 1
        if a[position] < key:
            lo = position + 1
        else:
            hi = position - 1
    return -1, comparisons


ALGORITHMS = {
    "linear": linear_search,
    "binary": binary_search,
    "interpolation": interpolation_search,
}
SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5
N_KEYS = 100


def make_dataset(n: int, distribution: str, rng: random.Random) -> list[int]:
    if distribution == "uniform":
        return sorted(rng.randint(0, 10 * n) for _ in range(n))
    if distribution == "exponential":
        return sorted(int(rng.expovariate(1.0 / 1000.0)) for _ in range(n))
    raise ValueError(f"неизвестное распределение: {distribution!r}")


def pick_queries(a: list[int], rng: random.Random, count: int, present: bool) -> list[int]:
    if present:
        return [a[rng.randrange(len(a))] for _ in range(count)]
    values = set(a)
    missing_inside = [value for value in range(a[0], a[-1] + 1) if value not in values]
    if len(missing_inside) >= count:
        return rng.sample(missing_inside, count)
    result = list(missing_inside)
    while len(result) < count:
        candidate = a[-1] + 1 + rng.randrange(max(2, a[-1] + 1))
        if candidate not in values:
            result.append(candidate)
    return result[:count]


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def self_check() -> None:
    """Проверка пустых/краевых входов и эталонное сравнение на 300 случаях."""
    for name, search in ALGORITHMS.items():
        expect(search([], 1) == (-1, 0), f"{name}: empty")
        expect(search([7], 7)[0] == 0, f"{name}: singleton hit")
        expect(search([7], 3)[0] == -1, f"{name}: singleton miss")
        sample = [1, 3, 3, 5, 8, 13, 21]
        expect(search(sample, 1)[0] == 0, f"{name}: first")
        expect(search(sample, 21)[0] == 6, f"{name}: last")
        expect(search(sample, 4)[0] == -1, f"{name}: missing inside")
        expect(search(sample, 100)[0] == -1, f"{name}: missing above")
        expect(search([5, 5, 5, 5], 5)[0] >= 0, f"{name}: equal endpoints")

    rng = random.Random(0)
    for _ in range(300):
        values = sorted(rng.randint(0, 60) for _ in range(rng.randint(0, 40)))
        key = rng.randint(-5, 65)
        left = bisect.bisect_left(values, key)
        expected_present = left < len(values) and values[left] == key
        expect(expected_present == (key in values), "bisect and in disagree")
        for name, search in ALGORITHMS.items():
            index, comparisons = search(values, key)
            expect(comparisons >= 0, f"{name}: negative comparison count")
            if expected_present:
                expect(index >= 0 and values[index] == key, f"{name}: invalid found index")
            else:
                expect(index == -1, f"{name}: returned absent key")
        if expected_present:
            expect(linear_search(values, key)[0] == values.index(key), "linear must return first index")
            expect(binary_search(values, key)[0] == left, "binary lower bound")
    print("self_check:")
    print("  пустой массив, границы, дубликаты и одинаковые края: OK")
    print("  300 массивов против in/list.index/bisect_left: OK")
    print("self_check: OK")


def bench(search, values: list[int], queries: list[int]) -> float:
    for key in queries:
        search(values, key)
    samples = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        for key in queries:
            search(values, key)
        samples.append(time.perf_counter() - start)
    return statistics.median(samples) / len(queries)


def average_comparisons(search, values: list[int], queries: list[int]) -> float:
    return statistics.mean(search(values, key)[1] for key in queries)


def log_slope(points: list[tuple[int, float]]) -> float:
    xs = [math.log10(n) for n, _ in points]
    ys = [math.log10(max(value, 1e-15)) for _, value in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def plot_results(results: dict, output: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for distribution in ("uniform", "exponential"):
        for metric, ylabel, filename in (
            ("comparisons", "среднее число сравнений", "comparisons"),
            ("seconds", "медианное время на один поиск, с", "time"),
        ):
            fig, ax = plt.subplots(figsize=(9, 5))
            for algorithm in ALGORITHMS:
                for presence in ("present", "absent"):
                    points = results[distribution][metric][algorithm][presence]
                    ax.plot([n for n, _ in points], [v for _, v in points], marker="o",
                            label=f"{algorithm}, {presence} (наклон {log_slope(points):.2f})")
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_xlabel("размер массива n")
            ax.set_ylabel(ylabel)
            ax.set_title(f"{distribution}: {ylabel}")
            ax.grid(True, which="both", linewidth=0.35)
            ax.legend(fontsize=8, ncol=2)
            fig.tight_layout()
            fig.savefig(output / f"lab06_{distribution}_{filename}.png", dpi=150)
            plt.close(fig)


def run_benchmarks(seed: int, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    metrics = ("comparisons", "seconds")
    results = {
        distribution: {metric: {algorithm: {kind: [] for kind in ("present", "absent")}
                                for algorithm in ALGORITHMS} for metric in metrics}
        for distribution in ("uniform", "exponential")
    }
    rows = []
    for distribution in ("uniform", "exponential"):
        print(f"\nРаспределение: {distribution}")
        for n in SIZES:
            values = make_dataset(n, distribution, rng)
            for present in (True, False):
                kind = "present" if present else "absent"
                queries = pick_queries(values, rng, N_KEYS, present)
                for name, search in ALGORITHMS.items():
                    comparisons = average_comparisons(search, values, queries)
                    seconds = bench(search, values, queries)
                    results[distribution]["comparisons"][name][kind].append((n, comparisons))
                    results[distribution]["seconds"][name][kind].append((n, seconds))
                    rows.append((distribution, kind, n, name, f"{comparisons:.6g}", f"{seconds:.9g}"))
                    print(f"n={n:>7} {kind:<7} {name:<13} comparisons={comparisons:>9.2f} time={seconds:.3e} s")
    with (output / "lab06_timings.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(("distribution", "query_kind", "n", "algorithm", "mean_comparisons", "median_seconds_per_search"))
        writer.writerows(rows)
    plot_results(results, output)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", required=True, type=int)
    parser.add_argument("--out", type=Path, default=Path("lab06"))
    args = parser.parse_args()
    seed = 30 + args.variant
    print(f"Вариант {args.variant}, seed={seed}")
    self_check()
    run_benchmarks(seed, args.out)


if __name__ == "__main__":
    main()
