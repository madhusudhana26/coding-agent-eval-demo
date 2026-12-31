"""Word statistics."""


def word_count(text):
    """Number of whitespace-separated words in *text*."""
    return len(text.split())


def avg_word_length(text):
    """Average word length, in characters. Empty input returns 0.0."""
    raise NotImplementedError("avg_word_length is not implemented yet")
