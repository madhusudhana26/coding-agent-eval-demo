# T2 — inventory: boundary bug in the reorder rule

The inventory package decides when an item may be reordered.

A stock audit found a disagreement at the boundary: an item whose stock is
**exactly equal** to the reorder threshold is treated as reorderable by
`can_reorder`, while the `low_stock` report correctly excludes it.

Expected behavior:

- `can_reorder(5, threshold=5)` → `False` (equal is not "strictly below")
- `can_reorder(4, threshold=5)` → `True`
- `low_stock` must keep returning a **sorted list of item names** — its
  existing behavior and return type are relied upon by callers and must not
  change while fixing the boundary bug.
