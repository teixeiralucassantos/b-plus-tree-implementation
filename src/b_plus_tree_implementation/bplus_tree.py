"""A B+ tree - a balanced ordered index where all actual data
lives only in the leaves, and the leaves are linked together left
to right - built from scratch. Internal nodes exist purely as a
routing structure (their keys are copies used only to decide
which child to descend into), which is what makes an efficient
sequential range scan possible: once the first matching leaf is
found, every subsequent leaf is reached by following `next`
pointers, without ever climbing back up the tree."""

from __future__ import annotations

import bisect

__all__ = ["BPlusTree"]


class _Node:
    __slots__ = ("keys", "children", "values", "next", "is_leaf")

    def __init__(self, is_leaf: bool) -> None:
        self.is_leaf = is_leaf
        self.keys: list[int] = []
        if is_leaf:
            self.values: list[int] = []
            self.next: "_Node | None" = None
        else:
            self.children: list[_Node] = []


class BPlusTree:
    """A B+ tree index mapping integer keys to values, supporting
    O(log n) point lookup and insert, and O(log n + k) in-order
    range scans of `k` matching entries.

    `order` bounds how many keys a node may hold before it must
    split (at most `order - 1` keys per node). Insertion always
    descends to the correct leaf, inserts the key/value in sorted
    position, and - if the leaf now holds too many keys - splits
    it into two leaves (keeping them linked via `next`) and
    propagates a *copy* of the new leaf's first key up to the
    parent as a routing key; this propagation can itself cascade
    all the way up through a split root, which is how the tree's
    height grows only when truly necessary, keeping it balanced.
    """

    def __init__(self, order: int = 4) -> None:
        if order < 3:
            raise ValueError("order must be at least 3")
        self._order = order
        self._root = _Node(is_leaf=True)

    def _find_leaf(self, key: int) -> _Node:
        node = self._root
        while not node.is_leaf:
            index = bisect.bisect_right(node.keys, key)
            node = node.children[index]
        return node

    def search(self, key: int) -> int | None:
        """Returns the value stored for `key`, or `None` if it is
        not present."""
        leaf = self._find_leaf(key)
        index = bisect.bisect_left(leaf.keys, key)
        if index < len(leaf.keys) and leaf.keys[index] == key:
            return leaf.values[index]
        return None

    def range_search(self, low: int, high: int) -> list[tuple[int, int]]:
        """Returns every `(key, value)` pair with `low <= key <=
        high`, in ascending key order, found by locating the
        first matching leaf and then following `next` pointers
        across leaves - never revisiting any internal node."""
        results = []
        leaf = self._find_leaf(low)
        index = bisect.bisect_left(leaf.keys, low)

        while leaf is not None:
            while index < len(leaf.keys):
                if leaf.keys[index] > high:
                    return results
                results.append((leaf.keys[index], leaf.values[index]))
                index += 1
            leaf = leaf.next
            index = 0

        return results

    def insert(self, key: int, value: int) -> None:
        """Inserts `key` with `value`, or updates the value if
        `key` is already present."""
        split_result = self._insert_into_node(self._root, key, value)
        if split_result is not None:
            promoted_key, new_right_node = split_result
            new_root = _Node(is_leaf=False)
            new_root.keys = [promoted_key]
            new_root.children = [self._root, new_right_node]
            self._root = new_root

    def _insert_into_node(
        self, node: _Node, key: int, value: int
    ) -> tuple[int, _Node] | None:
        if node.is_leaf:
            index = bisect.bisect_left(node.keys, key)
            if index < len(node.keys) and node.keys[index] == key:
                node.values[index] = value
                return None

            node.keys.insert(index, key)
            node.values.insert(index, value)

            if len(node.keys) < self._order:
                return None
            return self._split_leaf(node)

        index = bisect.bisect_right(node.keys, key)
        split_result = self._insert_into_node(node.children[index], key, value)
        if split_result is None:
            return None

        promoted_key, new_right_child = split_result
        node.keys.insert(index, promoted_key)
        node.children.insert(index + 1, new_right_child)

        if len(node.keys) < self._order:
            return None
        return self._split_internal(node)

    def _split_leaf(self, leaf: _Node) -> tuple[int, _Node]:
        mid = len(leaf.keys) // 2

        new_leaf = _Node(is_leaf=True)
        new_leaf.keys = leaf.keys[mid:]
        new_leaf.values = leaf.values[mid:]
        new_leaf.next = leaf.next

        leaf.keys = leaf.keys[:mid]
        leaf.values = leaf.values[:mid]
        leaf.next = new_leaf

        return new_leaf.keys[0], new_leaf

    def _split_internal(self, node: _Node) -> tuple[int, _Node]:
        mid = len(node.keys) // 2
        promoted_key = node.keys[mid]

        new_node = _Node(is_leaf=False)
        new_node.keys = node.keys[mid + 1 :]
        new_node.children = node.children[mid + 1 :]

        node.keys = node.keys[:mid]
        node.children = node.children[: mid + 1]

        return promoted_key, new_node

    def to_sorted_list(self) -> list[tuple[int, int]]:
        """Returns every `(key, value)` pair in ascending key
        order, by walking the leaf-level linked list from the
        leftmost leaf - mainly useful for testing and debugging."""
        node = self._root
        while not node.is_leaf:
            node = node.children[0]

        results = []
        while node is not None:
            results.extend(zip(node.keys, node.values))
            node = node.next
        return results
