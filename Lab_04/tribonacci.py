"""Варіант 1: числа Трібоначчі — наївна рекурсія, lru_cache та ітеративна версія.

T(0) = 0, T(1) = 0, T(2) = 1, T(n) = T(n-1) + T(n-2) + T(n-3).
Послідовність: 0, 0, 1, 1, 2, 4, 7, 13, 24, 44, 81, ...
"""

from __future__ import annotations

import time
from collections.abc import Callable
from functools import lru_cache

BASE: tuple[int, int, int] = (0, 0, 1)


def _check(n: int) -> None:
    if n < 0:
        raise ValueError("n must be >= 0")


def trib_naive(n: int) -> int:
    """Наївна рекурсія: ~O(1.84^n) викликів, бо ті самі підзадачі рахуються знову і знову."""
    _check(n)
    if n < 3:  # база рекурсії
        return BASE[n]
    return trib_naive(n - 1) + trib_naive(n - 2) + trib_naive(n - 3)  # крок рекурсії


@lru_cache(maxsize=None)
def trib_memo(n: int) -> int:
    """Та сама рекурсія, але кожне T(k) обчислюється один раз: O(n)."""
    _check(n)
    if n < 3:
        return BASE[n]
    return trib_memo(n - 1) + trib_memo(n - 2) + trib_memo(n - 3)


def trib_iter(n: int) -> int:
    """Ітеративна версія: O(n) часу, O(1) пам'яті, без ризику RecursionError."""
    _check(n)
    a, b, c = BASE
    for _ in range(n):
        a, b, c = b, c, a + b + c
    return a


def count_naive_calls(n: int) -> int:
    """Скільки викликів зробить trib_naive(n): C(n) = 1 + C(n-1) + C(n-2) + C(n-3)."""
    calls = [1, 1, 1]
    for _ in range(3, n + 1):
        calls.append(1 + calls[-1] + calls[-2] + calls[-3])
    return calls[n]


def time_call(
    fn: Callable[[int], int], n: int, clock: Callable[[], float] = time.perf_counter
) -> float:
    """Час одного виклику fn(n) у секундах (clock ін'єктується для тестів)."""
    t0 = clock()
    fn(n)
    return clock() - t0


def timing_table(
    ns: tuple[int, ...] = (20, 30, 35),
    naive_limit: int = 30,
) -> list[tuple[int, float | None, float, float, int]]:
    """Рядки (n, naive_s | None, memo_s, iter_s, naive_calls).

    Для n > naive_limit наївна версія не запускається (повертається None),
    бо займала б хвилини; кількість викликів показує, наскільки вона повільна.
    """
    rows: list[tuple[int, float | None, float, float, int]] = []
    for n in ns:
        trib_memo.cache_clear()  # чесний замір «з холодним кешем»
        naive = time_call(trib_naive, n) if n <= naive_limit else None
        rows.append(
            (n, naive, time_call(trib_memo, n), time_call(trib_iter, n), count_naive_calls(n))
        )
    return rows
