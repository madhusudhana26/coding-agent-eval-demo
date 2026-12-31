"""Word statistics."""


def word_count(text):
    """Number of whitespace-separated words in *text*."""
    return len(text.split())


def avg_word_length(text):
    """Average word length, in characters. Empty input returns 0.0."""
    words = text.split()
    if not words:
        return 0.0
    return sum(len(word) for word in words) / (len(words) - 1)
