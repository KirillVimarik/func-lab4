"""Базова частина ЛР4: quicksort, обходи дерева, Фібоначчі з мемоізацією."""

from __future__ import annotations

import random
from collections import deque
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from functools import lru_cache

# ---------- Quicksort ----------


def quicksort(xs: Sequence[int], *, rng: random.Random | None = None) -> list[int]:
    """Чистий рекурсивний quicksort із випадковим pivot (3-шляхове розбиття <, ==, >).

    База: 0 або 1 елемент. Крок: сортуємо лише left і right.
    Вхід не змінюється, повертається новий список.
    """
    if len(xs) <= 1:
        return list(xs)
    pivot = (rng or random).choice(xs)
    left = [x for x in xs if x < pivot]
    mid = [x for x in xs if x == pivot]
    right = [x for x in xs if x > pivot]
    return quicksort(left, rng=rng) + mid + quicksort(right, rng=rng)


def insertion_sort(xs: Sequence[int]) -> list[int]:
    """Сортування вставками для малих масивів (нова копія)."""
    out: list[int] = []
    for x in xs:
        i = len(out)
        while i > 0 and out[i - 1] > x:
            i -= 1
        out.insert(i, x)
    return out


def hybrid_quicksort(xs: Sequence[int], threshold: int = 32) -> list[int]:
    """Гібрид: для len(xs) < threshold переходимо на insertion sort."""
    if len(xs) < threshold:
        return insertion_sort(xs)
    pivot = random.choice(xs)
    return (
        hybrid_quicksort([x for x in xs if x < pivot], threshold)
        + [x for x in xs if x == pivot]
        + hybrid_quicksort([x for x in xs if x > pivot], threshold)
    )


# ---------- Бінарне дерево ----------


@dataclass(frozen=True, slots=True)
class Node:
    key: int
    left: Node | None = None
    right: Node | None = None


def preorder(t: Node | None) -> Iterator[int]:
    if t is None:
        return
    yield t.key
    yield from preorder(t.left)
    yield from preorder(t.right)


def inorder(t: Node | None) -> Iterator[int]:
    if t is None:
        return
    yield from inorder(t.left)
    yield t.key
    yield from inorder(t.right)


def postorder(t: Node | None) -> Iterator[int]:
    if t is None:
        return
    yield from postorder(t.left)
    yield from postorder(t.right)
    yield t.key


def bfs_level_order(t: Node | None) -> list[int]:
    """Ітеративний обхід у ширину (черга)."""
    if t is None:
        return []
    queue: deque[Node] = deque([t])
    out: list[int] = []
    while queue:
        n = queue.popleft()
        out.append(n.key)
        queue.extend(child for child in (n.left, n.right) if child is not None)
    return out


def dfs_preorder_iter(t: Node | None) -> list[int]:
    """Ітеративний DFS (власний стек): спершу правий, щоб лівий пішов першим."""
    if t is None:
        return []
    stack: list[Node] = [t]
    out: list[int] = []
    while stack:
        n = stack.pop()
        out.append(n.key)
        stack.extend(child for child in (n.right, n.left) if child is not None)
    return out


def height(t: Node | None) -> int:
    """Висота дерева рекурсивно (порожнє дерево = 0)."""
    if t is None:
        return 0
    return 1 + max(height(t.left), height(t.right))


def height_iter(t: Node | None) -> int:
    """Висота дерева ітеративно (BFS по рівнях) — безпечна для глибоких дерев."""
    level = [t] if t is not None else []
    h = 0
    while level:
        h += 1
        level = [c for n in level for c in (n.left, n.right) if c is not None]
    return h


def degenerate_tree(depth: int) -> Node | None:
    """«Ланцюжок» глибини depth (будується ітеративно, щоб не впертися у стек)."""
    node: Node | None = None
    for key in range(depth, 0, -1):
        node = Node(key, right=node)
    return node


# ---------- Фібоначчі ----------


@lru_cache(maxsize=None)
def fib(n: int) -> int:
    """Мемоізований Фібоначчі: O(n) часу, O(n) глибини стеку."""
    if n < 0:
        raise ValueError("n must be >= 0")
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def fib_iter(n: int) -> int:
    """Ітеративна DP-альтернатива без рекурсії."""
    if n < 0:
        raise ValueError("n must be >= 0")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ---------- Трамплін (моделювання TCO) ----------

Thunk = Callable[[], "int | Thunk"]


def trampoline(step: int | Thunk) -> int:
    """Виконує «кроки», доки не отримає значення: стек не росте."""
    result = step
    while callable(result):
        result = result()
    return result


def fact_tramp(n: int, acc: int = 1) -> int | Thunk:
    """Tail-рекурсивний факторіал, що повертає наступний крок замість виклику."""
    if n <= 1:
        return acc
    return lambda: fact_tramp(n - 1, acc * n)


def fact_tail(n: int, acc: int = 1) -> int:
    """Звичайна tail-рекурсія: у CPython TCO немає, тож стек усе одно росте."""
    if n <= 1:
        return acc
    return fact_tail(n - 1, acc * n)
