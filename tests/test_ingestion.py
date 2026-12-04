import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.ingestion import REQUIRED_COLUMNS, validate_file


class ValidateSalesCsvTests(unittest.TestCase):
    def write_csv(self, folder, row):
        path = Path(folder) / "sales.csv"
        pd.DataFrame([row], columns=REQUIRED_COLUMNS).to_csv(path, index=False)
        return path

    def test_valid_row_is_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_csv(folder, [
                "O1", "2026-01-01", "Laptop", "Electronics",
                "North", "C1", 2, 100.0
            ])
            valid, invalid = validate_file(path)
            self.assertEqual(len(valid), 1)
            self.assertTrue(invalid.empty)

    def test_fractional_quantity_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_csv(folder, [
                "O1", "2026-01-01", "Laptop", "Electronics",
                "North", "C1", 1.5, 100.0
            ])
            valid, invalid = validate_file(path)
            self.assertTrue(valid.empty)
            self.assertEqual(len(invalid), 1)

    def test_negative_price_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_csv(folder, [
                "O1", "2026-01-01", "Laptop", "Electronics",
                "North", "C1", 1, -1
            ])
            valid, invalid = validate_file(path)
            self.assertTrue(valid.empty)
            self.assertEqual(len(invalid), 1)

    def test_invalid_date_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write_csv(folder, [
                "O1", "not-a-date", "Laptop", "Electronics",
                "North", "C1", 1, 100
            ])
            valid, invalid = validate_file(path)
            self.assertTrue(valid.empty)
            self.assertEqual(len(invalid), 1)


if __name__ == "__main__":
    unittest.main()
