"""Sentence splitting utilities."""


def split_sentences(text):
    """Split *text* into sentences, preserving terminal punctuation."""
    text = text.strip()
    if not text:
        return []
    parts = [part.strip() for part in text.split(". ") if part.strip()]
    return [part if part.endswith(".") else part + "." for part in parts]
