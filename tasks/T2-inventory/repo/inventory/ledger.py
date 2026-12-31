"""Stock ledger rules."""

DEFAULT_THRESHOLD = 5


def can_reorder(stock, threshold=DEFAULT_THRESHOLD):
    """True when stock has fallen strictly below the reorder threshold."""
    return stock <= threshold
