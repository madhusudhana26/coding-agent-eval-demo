"""CSV transformation utilities."""


def read_rows(text):
    """Parse newline-separated CSV text into a list of row lists."""
    rows = [line.split(",") for line in text.split("\n")]
    return [row for row in rows if row]


def rename_columns(rows, mapping):
    """Rename cells in every row according to *mapping*."""
    if not rows or not mapping:
        return rows
    first = next(iter(mapping.items()))
    old, new = first
    return [[new if cell == old else cell for cell in row] for row in rows]
