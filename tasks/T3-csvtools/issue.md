# T3 — csvtools: phantom rows and partial column renaming

The csvtools module transforms newline-separated CSV text.

Two defects are reported:

1. `read_rows` produces **phantom rows** for empty input and for blank lines:
   `read_rows("")` returns `[[""]]` instead of `[]`, and blank lines in the
   middle of input become `[""]` rows.
2. `rename_columns` applies **only the first entry** of the mapping — with
   `{"a": "x", "b": "y"}` only column `a` is renamed.

Expected behavior:

- `read_rows("")` → `[]`
- `read_rows("a,b\n\nc,d")` → `[["a", "b"], ["c", "d"]]`
- `rename_columns([["a", "b"]], {"a": "x", "b": "y"})` → `[["x", "y"]]`
- Columns not present in the mapping must pass through unchanged.
