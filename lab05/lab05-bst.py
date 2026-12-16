#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР5. BST: операции, обходы и поиск. Вариант запускается с --variant N."""
from __future__ import annotations

import argparse
import csv
import math
import random
import statistics
import time
from collections import deque
from pathlib import Path


class Node:
    """Узел бинарного дерева поиска."""
    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Node | None = None
        self.right: Node | None = None


class BST:
    """BST без повторяющихся ключей; время операций O(h)."""
    def __init__(self) -> None:
        self.root: Node | None = None

    def insert(self, key: int) -> None:
        if self.root is None:
            self.root = Node(key)
            return
        node = self.root
        while True:
            if key == node.key:
                return
            if key < node.key:
                if node.left is None:
                    node.left = Node(key)
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = Node(key)
                    return
                node = node.right

    def search(self, key: int) -> bool:
        node = self.root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def delete(self, key: int) -> None:
        parent: Node | None = None
        node = self.root
        while node is not None and node.key != key:
            parent = node
            node = node.left if key < node.key else node.right
        if node is None:
            return

        if node.left is not None and node.right is not None:
            successor_parent = node
            successor = node.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            node.key = successor.key
            parent, node = successor_parent, successor

        child = node.left if node.left is not None else node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child

    def in_order(self) -> list[int]:
        result: list[int] = []
        def visit(node: Node | None) -> None:
            if node is not None:
                visit(node.left)
                result.append(node.key)
                visit(node.right)
        visit(self.root)
        return result

    def pre_order(self) -> list[int]:
        result: list[int] = []
        def visit(node: Node | None) -> None:
            if node is not None:
                result.append(node.key)
                visit(node.left)
                visit(node.right)
        visit(self.root)
        return result

    def post_order(self) -> list[int]:
        result: list[int] = []
        def visit(node: Node | None) -> None:
            if node is not None:
                visit(node.left)
                visit(node.right)
                result.append(node.key)
        visit(self.root)
        return result

    def level_order(self) -> list[int]:
        if self.root is None:
            return []
        result, queue = [], deque([self.root])
        while queue:
            node = queue.popleft()
            result.append(node.key)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        return result

    def height(self) -> int:
        def get_height(node: Node | None) -> int:
            if node is None:
                return -1
            return 1 + max(get_height(node.left), get_height(node.right))
        return get_height(self.root)

    def size(self) -> int:
        def count(node: Node | None) -> int:
            return 0 if node is None else 1 + count(node.left) + count(node.right)
        return count(self.root)


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def self_check() -> None:
    empty = BST()
    expect(empty.in_order() == [] and empty.height() == -1 and empty.size() == 0,
           "пустое дерево")
    empty.delete(1)
    tree = BST()
    for key in (5, 2, 8, 1, 3):
        tree.insert(key)
    tree.delete(1)  # лист
    expect(tree.in_order() == [2, 3, 5, 8], "удаление листа")
    tree.delete(2)  # один ребёнок
    expect(tree.in_order() == [3, 5, 8], "удаление узла с одним ребёнком")
    tree.delete(5)  # два ребёнка, successor 8
    expect(tree.in_order() == [3, 8], "удаление узла с двумя детьми")
    known = BST()
    for key in (4, 2, 6, 1, 3, 5, 7):
        known.insert(key)
    expect(known.in_order() == [1, 2, 3, 4, 5, 6, 7], "in-order")
    expect(known.pre_order() == [4, 2, 1, 3, 6, 5, 7], "pre-order")
    expect(known.post_order() == [1, 3, 2, 5, 7, 6, 4], "post-order")
    expect(known.level_order() == [4, 2, 6, 1, 3, 5, 7], "level-order")
    skewed = BST()
    for key in range(30):
        skewed.insert(key)
    expect(skewed.height() == 29, "sorted insertion creates a degenerate tree")
    rng = random.Random(0)
    for _ in range(100):
        candidate, reference = BST(), set()
        for _ in range(rng.randint(1, 80)):
            key = rng.randint(-30, 30)
            if rng.random() < 0.6:
                candidate.insert(key)
                reference.add(key)
            else:
                candidate.delete(key)
                reference.discard(key)
            expect(candidate.in_order() == sorted(reference), "BST invariant against set/sorted")
        for key in range(-30, 31):
            expect(candidate.search(key) == (key in reference), "search against set")
        expect(candidate.size() == len(reference), "size against set")
    print("self_check:")
    print("  границы, обходы и три случая удаления: OK")
    print("  100 случайных последовательностей против set/sorted: OK")
    print("self_check: OK")


SIZES = [1_000, 3_000, 10_000, 30_000, 100_000]
REPEATS = 5
QUERIES = 1_000


def bench(call) -> float:
    call()
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        call()
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def slope(points: list[tuple[int, float]]) -> float:
    xs = [math.log10(n) for n, _ in points]
    ys = [math.log10(t) for _, t in points]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def run_benchmarks(seed: int, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    rows, graph = [], {"bst": [], "list": [], "height": []}
    print(f"{'n':>8} {'height':>8} {'BST, s':>12} {'list, s':>12}")
    for n in SIZES:
        keys = rng.sample(range(10 * n), n)
        queries = [rng.randrange(10 * n) for _ in range(QUERIES)]
        tree = BST()
        for key in keys:
            tree.insert(key)
        t_tree = bench(lambda: [tree.search(query) for query in queries])
        t_list = bench(lambda: [query in keys for query in queries])
        height = tree.height()
        graph["bst"].append((n, t_tree))
        graph["list"].append((n, t_list))
        graph["height"].append((n, float(height)))
        rows.append((n, height, f"{t_tree:.9g}", f"{t_list:.9g}"))
        print(f"{n:>8} {height:>8} {t_tree:>12.4e} {t_list:>12.4e}")

    with (output / "lab05_benchmark.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(("n", "bst_height", "bst_search_seconds", "list_search_seconds"))
        writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 5))
    for name in ("bst", "list"):
        points = graph[name]
        ax.plot([n for n, _ in points], [t for _, t in points], marker="o",
                label=f"{name} (log-log slope {slope(points):.2f})")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("число ключей n")
    ax.set_ylabel(f"медиана времени для {QUERIES} поисков, с")
    ax.set_title("Поиск в случайном BST и списке")
    ax.grid(True, which="both", linewidth=0.35)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "lab05_search.png", dpi=150)
    plt.close(fig)
    print(f"\nНаклон: BST {slope(graph['bst']):.3f}; list {slope(graph['list']):.3f}")
    return graph


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", required=True, type=int)
    parser.add_argument("--out", type=Path, default=Path("lab05"))
    args = parser.parse_args()
    seed = 30 + args.variant
    print(f"Вариант {args.variant}, seed={seed}")
    self_check()
    run_benchmarks(seed, args.out)


if __name__ == "__main__":
    main()
