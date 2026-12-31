"""Text statistics package."""

from .splitting import split_sentences
from .stats import avg_word_length, word_count

__all__ = ["split_sentences", "word_count", "avg_word_length"]
