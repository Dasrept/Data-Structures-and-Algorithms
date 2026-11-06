#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 4. MergeSort, Counting, Radix и HeapSort. Вариант 6."""
from __future__ import annotations

import argparse
import csv
import math
import random
import statistics
import time
from pathlib import Path


def merge(left: list, right: list, key=lambda x: x) -> list:
    """Стабильное слияние: при равных ключах первым берётся элемент left."""
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def merge_sort(a: list, key=lambda x: x) -> list:
    """Стабильный MergeSort: O(n log n) времени и O(n) дополнительной памяти."""
    if len(a) <= 1:
        return list(a)
    middle = len(a) // 2
    return merge(merge_sort(a[:middle], key), merge_sort(a[middle:], key), key)


def counting_sort(a: list[int], key_max: int) -> list[int]:
    """Устойчивая сортировка подсчётом: O(n+k), k=key_max+1."""
    if key_max < 0 or any(not isinstance(x, int) or x < 0 or x > key_max for x in a):
        raise ValueError("ключи должны быть целыми из диапазона [0, key_max]")
    counts = [0] * (key_max + 1)
    for value in a:
        counts[value] += 1
    for i in range(1, len(counts)):
        counts[i] += counts[i - 1]
    result = [0] * len(a)
    for value in reversed(a):
        counts[value] -= 1
        result[counts[value]] = value
    return result


def radix_sort_lsd(a: list[int]) -> list[int]:
    """LSD RadixSort по десятичным разрядам; каждый проход устойчив."""
    if any(not isinstance(x, int) or x < 0 for x in a):
        raise ValueError("RadixSort принимает неотрицательные целые")
    result = list(a)
    if not result:
        return result
    maximum, exponent = max(result), 1
    while maximum // exponent > 0:
        counts = [0] * 10
        for value in result:
            counts[(value // exponent) % 10] += 1
        for i in range(1, 10):
            counts[i] += counts[i - 1]
        output = [0] * len(result)
        for value in reversed(result):
            digit = (value // exponent) % 10
            counts[digit] -= 1
            output[counts[digit]] = value
        result = output
        exponent *= 10
    return result


def sift_down(a: list[int], i: int, n: int) -> None:
    """Восстановить свойство max-heap в a[0:n] начиная с вершины i."""
    while True:
        largest, left, right = i, 2 * i + 1, 2 * i + 2
        if left < n and a[left] > a[largest]:
            largest = left
        if right < n and a[right] > a[largest]:
            largest = right
        if largest == i:
            return
        a[i], a[largest] = a[largest], a[i]
        i = largest


def heap_sort(a: list[int]) -> None:
    """In-place HeapSort: O(n log n), дополнительная память O(1)."""
    for i in range(len(a) // 2 - 1, -1, -1):
        sift_down(a, i, len(a))
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        sift_down(a, 0, end)


def quick_sort(a: list[int], rng: random.Random | None = None) -> list[int]:
    """QuickSort из ЛР3: случайный pivot и трёхпутевое разбиение."""
    rng = rng or random.Random()
    result = list(a)

    def sort_range(lo: int, hi: int) -> None:
        while hi - lo > 1:
            pivot = result[rng.randrange(lo, hi)]
            lt = i = lo
            gt = hi
            while i < gt:
                if result[i] < pivot:
                    result[lt], result[i] = result[i], result[lt]
                    lt += 1
                    i += 1
                elif result[i] > pivot:
                    gt -= 1
                    result[i], result[gt] = result[gt], result[i]
                else:
                    i += 1
            if lt - lo < hi - gt:
                sort_range(lo, lt)
                lo = gt
            else:
                sort_range(gt, hi)
                hi = lt

    sort_range(0, len(result))
    return result


def heap_result(a: list[int]) -> list[int]:
    result = list(a)
    heap_sort(result)
    return result


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def self_check() -> None:
    """Границы, 300 случайных массивов, стабильность и in-place HeapSort."""
    algorithms = {
        "merge_sort": merge_sort,
        "counting_sort": lambda a: counting_sort(a, max(a, default=0)),
        "radix_sort_lsd": radix_sort_lsd,
        "heap_sort": heap_result,
        "quick_sort": lambda a: quick_sort(a, random.Random(0)),
    }
    cases = [[], [0], [7], [5, 5, 5], [1, 2, 3, 4], [4, 3, 2, 1]]
    for name, fn in algorithms.items():
        for values in cases:
            source = list(values)
            result = fn(source)
            expect(result == sorted(values), f"{name}: ошибка на {values}")
            expect(source == values, f"{name}: изменил вход")
    rng = random.Random(0)
    for _ in range(300):
        values = [rng.randrange(1000) for _ in range(rng.randrange(80))]
        for name, fn in algorithms.items():
            expect(fn(values) == sorted(values), f"{name}: не совпал с sorted()")
    pairs = [(rng.randrange(6), i) for i in range(100)]
    expect(merge_sort(pairs, key=lambda pair: pair[0]) == sorted(pairs, key=lambda pair: pair[0]),
           "MergeSort нарушил стабильность")
    heap = [9, 4, 7, 1, 3, 8, 2]
    for i in range(len(heap) // 2 - 1, -1, -1):
        sift_down(heap, i, len(heap))
    expect(all(heap[i] >= heap[2 * i + 1] for i in range(len(heap)) if 2 * i + 1 < len(heap)),
           "нарушено свойство кучи слева")
    expect(all(heap[i] >= heap[2 * i + 2] for i in range(len(heap)) if 2 * i + 2 < len(heap)),
           "нарушено свойство кучи справа")
    print("self_check:")
    print("  граничные случаи и 300 случайных массивов: OK")
    print("  стабильность MergeSort и свойство max-heap: OK")
    print("  HeapSort in-place, результат и перестановка входа: OK")
    print("self_check: OK")


SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5
SMALL_KEY_MAX = 100
WIDE_KEY_MAX = 10**9


def make_datasets(rng: random.Random, n: int) -> dict[str, list[int]]:
    almost = list(range(n))
    for _ in range(max(1, n // 100)):
        i, j = rng.randrange(n), rng.randrange(n)
        almost[i], almost[j] = almost[j], almost[i]
    return {
        "random_wide": [rng.randint(0, WIDE_KEY_MAX) for _ in range(n)],
        "random_small": [rng.randint(0, SMALL_KEY_MAX) for _ in range(n)],
        "sorted": list(range(n)),
        "reversed": list(range(n, 0, -1)),
        "almost_sorted": almost,
    }


def bench(fn, data: list[int]) -> float:
    fn(list(data))
    times = []
    for _ in range(REPEATS):
        values = list(data)
        start = time.perf_counter()
        fn(values)
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def slope(points: list[tuple[int, float]]) -> float:
    xs = [math.log10(n) for n, _ in points]
    ys = [math.log10(t) for _, t in points]
    mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / sum((x - mean_x) ** 2 for x in xs)


def plot_results(results: dict, output: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for distribution in ("random_small", "sorted", "random_wide"):
        figure, axis = plt.subplots(figsize=(9, 5))
        for name, groups in results.items():
            if distribution not in groups:
                continue
            points = groups[distribution]
            axis.plot([n for n, _ in points], [t for _, t in points], marker="o", label=f"{name} ({slope(points):.2f})")
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_title(f"Сортировки: {distribution}")
        axis.set_xlabel("размер массива n")
        axis.set_ylabel("медианное время, с")
        axis.grid(True, which="both", linewidth=0.35)
        axis.legend(fontsize=8)
        figure.tight_layout()
        figure.savefig(output / f"lab04_{distribution}.png", dpi=150)
        plt.close(figure)


def run_benchmarks(seed: int, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    algorithms = {
        "merge_sort": merge_sort,
        "counting_sort": lambda a: counting_sort(a, max(a, default=0)),
        "radix_sort_lsd": radix_sort_lsd,
        "heap_sort": heap_sort,
        "quick_sort": lambda a: quick_sort(a, random.Random(seed)),
        "sorted": sorted,
    }
    results = {name: {} for name in algorithms}
    rows = []
    rng = random.Random(seed)
    for n in SIZES:
        for distribution, data in make_datasets(rng, n).items():
            for name, fn in algorithms.items():
                if name == "counting_sort" and distribution == "random_wide":
                    rows.append((name, distribution, n, "SKIPPED"))
                    continue
                seconds = bench(fn, data)
                results[name].setdefault(distribution, []).append((n, seconds))
                rows.append((name, distribution, n, f"{seconds:.9g}"))
                print(f"n={n:>6} {distribution:<14} {name:<15} {seconds:.3e} c")
    with (output / "lab04_timings.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(("algorithm", "distribution", "n", "median_seconds"))
        writer.writerows(rows)
    plot_results(results, output)
    print("\nНаклоны log-log:")
    for name, groups in results.items():
        for distribution, points in groups.items():
            print(f"  {name:<15} {distribution:<14} {slope(points):.3f}")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", required=True, type=int)
    parser.add_argument("--out", type=Path, default=Path("lab04"))
    args = parser.parse_args()
    print(f"Вариант {args.variant}, seed={30 + args.variant}")
    self_check()
    run_benchmarks(30 + args.variant, args.out)


if __name__ == "__main__":
    main()
