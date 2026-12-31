"""Low-stock reporting."""


def low_stock(items, threshold):
    """Return the sorted names of items whose stock is strictly below *threshold*."""
    names = [item["name"] for item in items if item["stock"] < threshold]
    return sorted(names)
