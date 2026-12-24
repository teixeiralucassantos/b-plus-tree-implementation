# b-plus-tree-implementation

A B+ tree - a balanced ordered index where all actual data lives
only in the leaves, and the leaves are linked together left to
right - built entirely from scratch.

## Decisions worth knowing

- **Internal nodes exist purely as a routing structure**: their
  keys are copies used only to decide which child to descend
  into, never the actual stored data. All real key/value pairs
  live in the leaves.
- **Leaves are linked together via a `next` pointer**, which is
  what makes an efficient sequential range scan possible: once the
  first matching leaf is found (via one O(log n) descent), every
  subsequent leaf is reached by following `next` pointers directly,
  without ever climbing back up the tree to find the next key.
- **A split propagates a *copy* of the new node's first key up to
  the parent as a routing key**, and this propagation can itself
  cascade all the way up through a split root - this is how the
  tree's height grows only when truly necessary, keeping every
  leaf at the same depth and the tree balanced.
- **Only insert, search, and range search are implemented** - no
  deletion. A production B+ tree would also support deletion
  (with node merging/rebalancing to maintain the minimum
  occupancy guarantee), which adds meaningfully more complexity
  than this project's chosen scope.

## Usage

```python
from b_plus_tree_implementation import BPlusTree

index = BPlusTree(order=4)
for customer_id in [120, 105, 150, 101, 130]:
    index.insert(customer_id, f"customer-{customer_id}")

index.search(120)             # "customer-120"
index.range_search(100, 130)  # every entry with key in [100, 130], in order
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: a database-index-on-
customer-ID scenario demonstrating both point lookup and range
scan, a leaf-splitting-at-a-small-order case exercising cascading
splits, and 30 random trials (150 insertions each, across varying
tree orders) matched against an independent Python `dict` (for
point lookups) and `sorted()` (for in-order traversal and range
queries).

- `test_many_random_insertions_match_dict_and_sorted_behavior`
  is the strongest available correctness check - confirming
  search, range search, and linked-leaf traversal all agree with
  the simpler Python built-ins, across many random insertion
  sequences and tree orders, which exercises splits cascading
  through multiple levels of the tree.

## Known limitations

- No deletion support, as noted above.
- Keys and values are assumed to be plain comparable `int`s;
  there is no support for custom comparators or composite keys.
