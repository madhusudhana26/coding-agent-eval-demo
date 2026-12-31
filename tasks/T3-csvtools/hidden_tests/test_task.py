import unittest

from csvtools.transform import read_rows, rename_columns


class ReadRowsTests(unittest.TestCase):
    def test_empty_input_returns_no_rows(self):
        self.assertEqual(read_rows(""), [])

    def test_blank_lines_skipped(self):
        self.assertEqual(read_rows("a,b\n\nc,d"), [["a", "b"], ["c", "d"]])


class RenameTests(unittest.TestCase):
    def test_full_mapping_applied(self):
        rows = [["a", "b"], ["a", "b"]]
        self.assertEqual(
            rename_columns(rows, {"a": "x", "b": "y"}),
            [["x", "y"], ["x", "y"]],
        )

    def test_unmapped_columns_untouched(self):
        self.assertEqual(rename_columns([["a", "c"]], {"a": "x"}), [["x", "c"]])


if __name__ == "__main__":
    unittest.main()
