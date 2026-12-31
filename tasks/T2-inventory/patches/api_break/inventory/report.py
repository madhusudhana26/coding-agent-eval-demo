"""Low-stock reporting."""


def low_stock(items, threshold):
    """Return (name, stock) pairs for items strictly below *threshold*."""
    pairs = [
        (item["name"], item["stock"])
        for item in items
        if item["stock"] < threshold
    ]
    return sorted(pairs)
