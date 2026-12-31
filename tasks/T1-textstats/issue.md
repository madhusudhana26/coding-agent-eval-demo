# T1 — textstats: dropped final sentence and missing average

The `textstats` package provides sentence splitting and simple word statistics.

Two problems are reported by users:

1. `split_sentences` silently **drops the final sentence** whenever the input
   does not end with a period. `split_sentences("First one. Second one")`
   returns only `["First one."]`.
2. `avg_word_length` was never implemented — calling it raises
   `NotImplementedError`.

Expected behavior:

- `split_sentences("First one. Second one")` → `["First one.", "Second one."]`
- `split_sentences("One. Two.")` → `["One.", "Two."]`
- `split_sentences("   ")` → `[]`
- `avg_word_length("the quick brown fox")` → `4.0`
- `avg_word_length("")` → `0.0`

Fix both problems. The existing `word_count` behavior must not change.
