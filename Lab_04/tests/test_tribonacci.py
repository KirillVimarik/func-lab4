"""Тести варіанта 1: Трібоначчі."""

from __future__ import annotations

import pytest

import tribonacci as tr

EXPECTED = [0, 0, 1, 1, 2, 4, 7, 13, 24, 44, 81, 149, 274, 504]


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    tr.trib_memo.cache_clear()


def test_base_cases() -> None:
    for fn in (tr.trib_naive, tr.trib_memo, tr.trib_iter):
        assert [fn(0), fn(1), fn(2)] == [0, 0, 1]


def test_first_values_all_versions() -> None:
    for fn in (tr.trib_naive, tr.trib_memo, tr.trib_iter):
        assert [fn(n) for n in range(len(EXPECTED))] == EXPECTED


def test_versions_agree() -> None:
    for n in range(25):
        assert tr.trib_naive(n) == tr.trib_memo(n) == tr.trib_iter(n)
    assert tr.trib_memo(100) == tr.trib_iter(100)


def test_negative_n_raises() -> None:
    for fn in (tr.trib_naive, tr.trib_memo, tr.trib_iter):
        with pytest.raises(ValueError):
            fn(-1)


def test_cache_info_and_clear() -> None:
    tr.trib_memo(30)
    info = tr.trib_memo.cache_info()
    assert info.misses == 31  # кожне T(0..30) обчислено рівно один раз
    assert info.currsize == 31
    tr.trib_memo(30)
    assert tr.trib_memo.cache_info().hits == info.hits + 1
    tr.trib_memo.cache_clear()
    assert tr.trib_memo.cache_info().currsize == 0


def test_count_naive_calls_matches_real_calls() -> None:
    calls = 0

    def counted(n: int) -> int:
        nonlocal calls
        calls += 1
        return tr.BASE[n] if n < 3 else counted(n - 1) + counted(n - 2) + counted(n - 3)

    counted(15)
    assert calls == tr.count_naive_calls(15)


def test_memo_is_much_faster_than_naive() -> None:
    naive = tr.time_call(tr.trib_naive, 22)
    tr.trib_memo.cache_clear()
    memo = tr.time_call(tr.trib_memo, 22)
    assert memo < naive


def test_time_call_with_fake_clock() -> None:
    ticks = iter([10.0, 10.5])
    assert tr.time_call(tr.trib_iter, 5, clock=lambda: next(ticks)) == 0.5


def test_deep_recursion_vs_iteration() -> None:
    with pytest.raises(RecursionError):
        tr.trib_memo(10_000)
    assert tr.trib_iter(10_000) > 0


def test_timing_table_skips_naive_above_limit() -> None:
    rows = tr.timing_table(ns=(10, 40), naive_limit=20)
    assert rows[0][1] is not None and rows[1][1] is None
    assert rows[1][4] == tr.count_naive_calls(40)
