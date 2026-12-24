import random

from b_plus_tree_implementation import BPlusTree


class TestBPlusTree:
    def test_insert_and_search(self):
        tree = BPlusTree(order=4)
        items = [(10, 100), (20, 200), (5, 50), (15, 150), (25, 250), (1, 10), (30, 300)]
        for key, value in items:
            tree.insert(key, value)
        for key, value in items:
            assert tree.search(key) == value

    def test_searching_a_missing_key_returns_none(self):
        tree = BPlusTree(order=4)
        tree.insert(1, 10)
        assert tree.search(999) is None

    def test_updating_an_existing_key_overwrites_its_value(self):
        tree = BPlusTree(order=4)
        tree.insert(10, 100)
        tree.insert(10, 999)
        assert tree.search(10) == 999

    def test_to_sorted_list_matches_pythons_own_sorted(self):
        tree = BPlusTree(order=4)
        items = [(10, 100), (20, 200), (5, 50), (15, 150), (25, 250)]
        for key, value in items:
            tree.insert(key, value)
        assert tree.to_sorted_list() == sorted(items)

    def test_range_search_returns_only_keys_within_bounds_in_order(self):
        tree = BPlusTree(order=4)
        for key in [1, 5, 10, 15, 20, 25, 30]:
            tree.insert(key, key * 10)
        assert tree.range_search(10, 20) == [(10, 100), (15, 150), (20, 200)]

    def test_range_search_with_no_matches_returns_empty(self):
        tree = BPlusTree(order=4)
        tree.insert(1, 10)
        tree.insert(2, 20)
        assert tree.range_search(100, 200) == []

    def test_leaf_splitting_still_keeps_leaves_linked_in_order(self):
        tree = BPlusTree(order=3)
        for key in range(20):
            tree.insert(key, key)
        assert tree.to_sorted_list() == [(i, i) for i in range(20)]


class TestRandomStressAgainstDictAndSorted:
    def test_many_random_insertions_match_dict_and_sorted_behavior(self):
        """The core correctness property: search, range search,
        and in-order traversal via the linked leaves must all
        match an independent Python dict (for search) and
        sorted() (for order), across many random insertion
        sequences, orders, and range queries - including the
        cascading splits that propagate up through multiple
        levels of the tree."""
        rng = random.Random(1)
        for trial in range(30):
            order = rng.randint(3, 6)
            tree = BPlusTree(order=order)
            reference = {}
            for _ in range(150):
                key = rng.randint(0, 100)
                value = rng.randint(0, 1000)
                tree.insert(key, value)
                reference[key] = value
                assert tree.search(key) == value

            assert tree.to_sorted_list() == sorted(reference.items())

            low = rng.randint(0, 100)
            high = rng.randint(low, 100)
            expected_range = sorted(
                (k, v) for k, v in reference.items() if low <= k <= high
            )
            assert tree.range_search(low, high) == expected_range
