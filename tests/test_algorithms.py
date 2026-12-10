"""Тести базової частини ЛР4: quicksort, дерева, Фібоначчі, трамплін."""

from __future__ import annotations

import random

import pytest

import algorithms as alg

# ---------- quicksort ----------


def test_quicksort_basic() -> None:
    assert alg.quicksort([]) == []
    assert alg.quicksort([1]) == [1]
    assert alg.quicksort([3, 2, 1]) == [1, 2, 3]
    assert alg.quicksort([2, 2, 1, 3, 2]) == [1, 2, 2, 2, 3]


def test_quicksort_random_and_no_mutation() -> None:
    xs = [random.randint(-1000, 1000) for _ in range(1000)]
    original = list(xs)
    assert alg.quicksort(xs) == sorted(xs)
    assert alg.quicksort(xs, rng=random.Random(42)) == sorted(xs)
    assert xs == original


def test_hybrid_and_insertion() -> None:
    xs = [random.randint(0, 50) for _ in range(500)]  # багато дублікатів
    assert alg.hybrid_quicksort(xs) == sorted(xs)
    assert alg.insertion_sort([5, 1, 4]) == [1, 4, 5]


# ---------- дерево ----------


def sample_tree() -> alg.Node:
    #      4
    #     / \
    #    2   6
    #   / \   \
    #  1   3   7
    return alg.Node(4, alg.Node(2, alg.Node(1), alg.Node(3)), alg.Node(6, None, alg.Node(7)))


def test_traversals() -> None:
    t = sample_tree()
    assert list(alg.preorder(t)) == [4, 2, 1, 3, 6, 7]
    assert list(alg.inorder(t)) == [1, 2, 3, 4, 6, 7]
    assert list(alg.postorder(t)) == [1, 3, 2, 7, 6, 4]
    assert alg.bfs_level_order(t) == [4, 2, 6, 1, 3, 7]
    assert alg.dfs_preorder_iter(t) == [4, 2, 1, 3, 6, 7]


def test_empty_tree() -> None:
    assert list(alg.preorder(None)) == []
    assert alg.bfs_level_order(None) == []
    assert alg.dfs_preorder_iter(None) == []
    assert alg.height(None) == alg.height_iter(None) == 0


def test_height_recursive_and_iterative() -> None:
    assert alg.height(sample_tree()) == alg.height_iter(sample_tree()) == 3


def test_deep_tree_only_iterative_is_safe() -> None:
    deep = alg.degenerate_tree(5000)
    assert alg.height_iter(deep) == 5000
    assert len(alg.dfs_preorder_iter(deep)) == 5000
    with pytest.raises(RecursionError):
        alg.height(deep)


# ---------- Фібоначчі ----------


def test_fib_small() -> None:
    assert [alg.fib(i) for i in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


def test_fib_iter_matches() -> None:
    for n in range(50):
        assert alg.fib(n) == alg.fib_iter(n)


def test_fib_cache_clear_and_validation() -> None:
    alg.fib.cache_clear()
    assert alg.fib(0) == 0
    assert alg.fib.cache_info().currsize == 1
    with pytest.raises(ValueError):
        alg.fib(-1)
    with pytest.raises(ValueError):
        alg.fib_iter(-1)


# ---------- трамплін ----------


def test_trampoline_avoids_stack_growth() -> None:
    assert alg.trampoline(alg.fact_tramp(5)) == 120
    big = alg.trampoline(alg.fact_tramp(5000))  # стек не росте
    assert big > 0
    with pytest.raises(RecursionError):
        alg.fact_tail(5000)  # без TCO — переповнення
