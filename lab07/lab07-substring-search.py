#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 7: наивный поиск, КМП, Рабин–Карп и Бойер–Мур. Вариант 6."""
from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
import time
from pathlib import Path


def naive_search(text: str, pattern: str) -> tuple[list[int], int]:
    """Сдвиг окна на один символ; вернуть все вхождения и число сравнений."""
    if not pattern or len(pattern) > len(text):
        return [], 0
    found: list[int] = []
    comparisons = 0
    for start in range(len(text) - len(pattern) + 1):
        offset = 0
        while offset < len(pattern):
            comparisons += 1
            if text[start + offset] != pattern[offset]:
                break
            offset += 1
        if offset == len(pattern):
            found.append(start)
    return found, comparisons


def _prefix_function(pattern: str) -> tuple[list[int], int]:
    """pi[i] — длина наибольшего собственного префикса/суффикса pattern[:i+1]."""
    pi = [0] * len(pattern)
    comparisons = 0
    border = 0
    for i in range(1, len(pattern)):
        while border > 0:
            comparisons += 1
            if pattern[i] == pattern[border]:
                border += 1
                break
            border = pi[border - 1]
        else:
            comparisons += 1
            if pattern[i] == pattern[border]:
                border += 1
        pi[i] = border
    return pi, comparisons


def prefix_function(pattern: str) -> list[int]:
    """Отдельная публичная функция построения префикс-функции за O(m)."""
    return _prefix_function(pattern)[0]


def kmp_search(text: str, pattern: str) -> tuple[list[int], int]:
    """КМП за O(n+m); продолжение по pi после совпадения сохраняет перекрытия."""
    if not pattern or len(pattern) > len(text):
        return [], 0
    pi, comparisons = _prefix_function(pattern)
    found: list[int] = []
    i = matched = 0
    while i < len(text):
        comparisons += 1
        if text[i] == pattern[matched]:
            i += 1
            matched += 1
            if matched == len(pattern):
                found.append(i - matched)
                matched = pi[matched - 1]
        elif matched:
            matched = pi[matched - 1]
        else:
            i += 1
    return found, comparisons


def rabin_karp_search(
    text: str, pattern: str, base: int = 256, mod: int = 1_000_000_007
) -> tuple[list[int], int]:
    """Полиномиальный rolling hash; каждое совпадение хешей проверяется символами."""
    if mod <= 0 or base <= 0:
        raise ValueError("base и mod должны быть положительными")
    n, m = len(text), len(pattern)
    if not pattern or m > n:
        return [], 0
    high = pow(base, m - 1, mod)
    pattern_hash = window_hash = 0
    for i in range(m):
        pattern_hash = (pattern_hash * base + ord(pattern[i])) % mod
        window_hash = (window_hash * base + ord(text[i])) % mod

    found: list[int] = []
    comparisons = 0
    for start in range(n - m + 1):
        if pattern_hash == window_hash:
            equal = True
            for offset in range(m):
                comparisons += 1
                if text[start + offset] != pattern[offset]:
                    equal = False
                    break
            if equal:
                found.append(start)
        if start < n - m:
            window_hash = (
                base * (window_hash - ord(text[start]) * high) + ord(text[start + m])
            ) % mod
    return found, comparisons


def bad_char_table(pattern: str) -> dict[str, int]:
    """Индекс последнего вхождения каждого символа (поддерживает Unicode)."""
    return {char: index for index, char in enumerate(pattern)}


def good_suffix_table(pattern: str) -> tuple[list[int], int]:
    """Сдвиги сильного суффикса Бойера–Мура и сравнения символов препроцессинга."""
    m = len(pattern)
    shift = [0] * (m + 1)
    border_pos = [0] * (m + 1)
    comparisons = 0

    i, j = m, m + 1
    border_pos[i] = j
    while i > 0:
        while j <= m:
            comparisons += 1
            if pattern[i - 1] != pattern[j - 1]:
                if shift[j] == 0:
                    shift[j] = j - i
                j = border_pos[j]
            else:
                break
        i -= 1
        j -= 1
        border_pos[i] = j

    j = border_pos[0]
    for i in range(m + 1):
        if shift[i] == 0:
            shift[i] = j
        if i == j:
            j = border_pos[j]
    return shift, comparisons


def boyer_moore_search(text: str, pattern: str) -> tuple[list[int], int]:
    """Бойер–Мур с эвристиками плохого символа и хорошего суффикса."""
    n, m = len(text), len(pattern)
    if not pattern or m > n:
        return [], 0
    last = bad_char_table(pattern)
    good, comparisons = good_suffix_table(pattern)
    found: list[int] = []
    start = 0
    while start <= n - m:
        i = m - 1
        while i >= 0:
            comparisons += 1
            if pattern[i] != text[start + i]:
                break
            i -= 1
        if i < 0:
            found.append(start)
            start += good[0]
        else:
            bad_shift = i - last.get(text[start + i], -1)
            start += max(1, bad_shift, good[i + 1])
    return found, comparisons


ALGORITHMS = {
    "naive": naive_search,
    "kmp": kmp_search,
    "rabin_karp": rabin_karp_search,
    "boyer_moore": boyer_moore_search,
}
REPEATS = 5


def reference_occurrences(text: str, pattern: str) -> list[int]:
    """Эталон стандартной библиотеки; шаг 1 сохраняет перекрывающиеся вхождения."""
    if not pattern:
        return []
    result: list[int] = []
    start = text.find(pattern)
    while start != -1:
        result.append(start)
        start = text.find(pattern, start + 1)
    return result


def self_check() -> None:
    """Границы, перекрытия, коллизии и сравнение с эталоном на случайных данных."""
    assert prefix_function("abcabcd") == [0, 0, 0, 1, 2, 3, 0]
    assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
    cases = [
        ("", "a"), ("abc", ""), ("", ""), ("abc", "abcd"),
        ("abc", "abc"), ("aaaaa", "aaa"), ("abababa", "aba"),
        ("данныеданные", "данные"), ("xyz", "q"),
    ]
    for text, pattern in cases:
        expected = reference_occurrences(text, pattern)
        for name, search in ALGORITHMS.items():
            occurrences, comparisons = search(text, pattern)
            assert occurrences == expected, (name, text, pattern, occurrences, expected)
            assert comparisons >= 0

    # Все короткие строки над {a,b}: систематически проверяем перекрытия и сдвиги.
    words = [""]
    for length in range(1, 8):
        words.extend("".join(bits) for bits in _binary_words(length))
    for text in words:
        for pattern in words:
            expected = reference_occurrences(text, pattern)
            for name, search in ALGORITHMS.items():
                assert search(text, pattern)[0] == expected, (name, text, pattern)

    # mod=1 заставляет все хеши совпасть; точная проверка должна убрать ложные попадания.
    assert rabin_karp_search("abca", "bc", base=1, mod=1)[0] == [1]
    rng = random.Random(0)
    for _ in range(300):
        text = "".join(rng.choice("abc") for _ in range(rng.randint(0, 60)))
        pattern = "".join(rng.choice("abc") for _ in range(rng.randint(0, 12)))
        expected = reference_occurrences(text, pattern)
        for name, search in ALGORITHMS.items():
            assert search(text, pattern)[0] == expected, (name, text, pattern)
    print("self_check: OK — границы, перекрытия, Unicode, коллизия, "
          "300 случайных и полный короткий набор")


def _binary_words(length: int):
    for value in range(1 << length):
        yield "".join("b" if value & (1 << bit) else "a" for bit in range(length))


def median_time(search, text: str, pattern: str) -> float:
    search(text, pattern)  # обязательный прогрев
    samples = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        search(text, pattern)
        samples.append(time.perf_counter() - start)
    return statistics.median(samples)


def load_cases(data_dir: Path, variant: int) -> list[tuple[str, str, str]]:
    manifest = json.loads((data_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("variant") != variant or manifest.get("seed") != 30 + variant:
        raise ValueError("manifest.json относится к другому варианту или seed")
    cases = []
    for row in (data_dir / "patterns.txt").read_text(encoding="utf-8").splitlines():
        filename, pattern = row.split("\t", maxsplit=1)
        text = (data_dir / filename).read_text(encoding="utf-8").rstrip("\n")
        cases.append((filename.removesuffix(".txt"), text, pattern))
    if not cases:
        raise ValueError(f"В {data_dir / 'patterns.txt'} нет шаблонов")
    return cases


def run_benchmarks(data_dir: Path, output: Path, variant: int) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output.mkdir(parents=True, exist_ok=True)
    rows = []
    print("Текст | m | алгоритм | вхождений | сравнений | медиана, с")
    for text_kind, text, pattern in load_cases(data_dir, variant):
        expected = reference_occurrences(text, pattern)
        for name, search in ALGORITHMS.items():
            occurrences, comparisons = search(text, pattern)
            if occurrences != expected:
                raise AssertionError(
                    f"{name} не совпал с эталоном на {text_kind}, m={len(pattern)}"
                )
            seconds = median_time(search, text, pattern)
            rows.append((text_kind, len(text), len(pattern), name,
                         len(occurrences), comparisons, seconds))
            print(f"{text_kind:<22} {len(pattern):>2} {name:<13} {len(occurrences):>8} "
                  f"{comparisons:>12} {seconds:.6e}")

    with (output / "lab07_benchmark.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(("text", "text_length", "pattern_length", "algorithm",
                         "occurrences", "character_comparisons", "median_seconds"))
        writer.writerows(rows)

    for text_kind in sorted({row[0] for row in rows}):
        selected = [row for row in rows if row[0] == text_kind]
        display_name = {
            "texts_natural": "естественно-подобный текст",
            "texts_small_alphabet": "текст над малым алфавитом",
        }.get(text_kind, text_kind)
        for metric_index, metric_name, ylabel in (
            (5, "comparisons", "сравнения символов (включая препроцессинг)"),
            (6, "time", "медианное время, с"),
        ):
            fig, ax = plt.subplots(figsize=(9, 5))
            for algorithm in ALGORITHMS:
                by_length: dict[int, list[float]] = {}
                for row in selected:
                    if row[3] == algorithm:
                        by_length.setdefault(row[2], []).append(row[metric_index])
                points = sorted((length, statistics.mean(values))
                                for length, values in by_length.items())
                ax.plot([point[0] for point in points], [point[1] for point in points],
                        marker="o", label=algorithm)
            if metric_name == "comparisons":
                ax.set_yscale("log")
            ax.set_xlabel("длина шаблона m")
            ax.set_ylabel(ylabel)
            ax.set_title(f"{display_name}: поиск подстроки")
            ax.grid(True, linewidth=0.4)
            ax.legend()
            fig.tight_layout()
            fig.savefig(output / f"lab07_{text_kind}_{metric_name}.png", dpi=150)
            plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", type=int, required=True)
    parser.add_argument("--data", type=Path, default=Path("lab07/data"))
    parser.add_argument("--out", type=Path, default=Path("lab07"))
    args = parser.parse_args()
    print(f"Вариант {args.variant}, seed={30 + args.variant}")
    self_check()
    run_benchmarks(args.data, args.out, args.variant)


if __name__ == "__main__":
    main()
