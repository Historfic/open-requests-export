"""Checks for export_open_requests.py. Run with: python -m unittest -v"""

import contextlib
import io
import os
import tempfile
import unittest

from export_open_requests import main, mock_get


def get_with_page_2_down(path):
    """Same mock API, except page 2 answers HTTP 503."""
    if path == "/requests?page=2":
        return 503, {"error": "service unavailable"}
    return mock_get(path)


def read_file(path):
    with open(path, newline="", encoding="utf-8") as f:
        return f.read()


class ExportOpenRequestsTest(unittest.TestCase):
    def setUp(self):
        # Each test gets its own empty folder, so no real CSV is touched.
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.csv_path = os.path.join(folder.name, "open_requests.csv")

    def test_writes_expected_csv(self):
        with contextlib.redirect_stdout(io.StringIO()):
            exit_code = main(output_path=self.csv_path)

        self.assertEqual(exit_code, 0)
        # R2 is closed, the second R1 is a duplicate,
        # and R3's title is quoted because it contains a comma.
        expected = (
            "id,title\n"
            "R1,Check meter\n"
            'R3,"Review pump, then log"\n'
        )
        self.assertEqual(read_file(self.csv_path), expected)

    def test_page_2_returns_503(self):
        old_content = "id,title\nOLD,from an earlier run\n"
        with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
            f.write(old_content)

        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            exit_code = main(get=get_with_page_2_down, output_path=self.csv_path)

        self.assertNotEqual(exit_code, 0)
        self.assertIn("/requests?page=2", errors.getvalue())
        self.assertIn("503", errors.getvalue())
        # The CSV that was already there must be unchanged.
        self.assertEqual(read_file(self.csv_path), old_content)


if __name__ == "__main__":
    unittest.main()
