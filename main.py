"""Точка входу лабораторної роботи №4, варіант 1: Трібоначчі, рекурсія та мемоізація."""

from __future__ import annotations

import argparse
import random
import sys

import algorithms as alg
import tribonacci as tr


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="ЛР4: рекурсія та мемоізація")
    parser.add_argument(
        "--naive-limit",
        type=int,
        default=30,
        help="найбільше n, для якого запускати наївну рекурсію (n=35 займає хвилини)",
    )
    args = parser.parse_args(argv)

    print("Трібоначчі T(0..12):", [tr.trib_memo(n) for n in range(13)])

    print(f"\nЧас обчислення T(n), секунди (наївна версія лише для n <= {args.naive_limit}):")
    print(f"{'n':>4} | {'naive':>10} | {'lru_cache':>10} | {'iter':>10} | {'викликів naive':>15}")
    for n, naive, memo, it, calls in tr.timing_table(naive_limit=args.naive_limit):
        naive_s = f"{naive:10.4f}" if naive is not None else f"{'—':>10}"
        print(f"{n:>4} | {naive_s} | {memo:10.6f} | {it:10.6f} | {calls:>15,}")

    tr.trib_memo.cache_clear()
    tr.trib_memo(35)
    print("\ntrib_memo.cache_info() після T(35):", tr.trib_memo.cache_info())
    tr.trib_memo.cache_clear()
    print("після cache_clear():", tr.trib_memo.cache_info())

    print("\nЛіміт рекурсії CPython:", sys.getrecursionlimit())
    try:
        tr.trib_memo(5000)
    except RecursionError:
        print("trib_memo(5000) -> RecursionError (немає TCO, стек глибиною ~n кадрів)")
    print(
        f"trib_iter(5000) має {len(str(tr.trib_iter(5000)))} цифр — ітерація стек не використовує"
    )

    xs = [random.randint(-50, 50) for _ in range(15)]
    print("\nquicksort:", alg.quicksort(xs))
    tree = alg.Node(4, alg.Node(2, alg.Node(1), alg.Node(3)), alg.Node(6, None, alg.Node(7)))
    print("preorder:", list(alg.preorder(tree)), " inorder:", list(alg.inorder(tree)))
    print("postorder:", list(alg.postorder(tree)), " bfs:", alg.bfs_level_order(tree))
    print("fib(0..10):", [alg.fib(i) for i in range(11)])
    big = alg.trampoline(alg.fact_tramp(3000))
    print(f"trampoline: 3000! обчислено без RecursionError ({big.bit_length()} біт)")


if __name__ == "__main__":
    main()
