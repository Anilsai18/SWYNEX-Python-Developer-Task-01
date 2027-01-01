
"""Three reproducible validation cases for the invoice parser."""
import csv
import tempfile
import unittest
import sys
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from invoice_parser import process_csv


class InvoiceParserTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        # Close all logging handlers before deleting temporary files.
        logging.shutdown()
        self.temp.cleanup()

    def write_csv(self, name, rows):
        path = self.root / name
        fields = [
            "invoice_id", "date", "customer_code",
            "quantity", "unit_price", "tax_rate"
        ]
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_t01_normal_input(self):
        source = (
            Path(__file__).resolve().parents[1]
            / "data" / "practice-data.csv"
        )
        result = process_csv(
            source,
            self.root / "valid.csv",
            self.root / "reject.csv",
            self.root / "normal.log"
        )
        self.assertEqual(
            result,
            {"accepted": 160, "rejected": 0, "total": 160}
        )

    def test_t02_missing_input(self):
        with self.assertRaises(FileNotFoundError):
            process_csv(
                self.root / "does-not-exist.csv",
                self.root / "valid.csv",
                self.root / "reject.csv",
                self.root / "missing.log"
            )

    def test_t03_constraint_violation(self):
        row = {
            "invoice_id": "INVOICE-TEST-001",
            "date": "2026-01-01",
            "customer_code": "CUSTOMER-TEST",
            "quantity": "0",
            "unit_price": "100",
            "tax_rate": "5"
        }

        source = self.write_csv("invalid.csv", [row])

        result = process_csv(
            source,
            self.root / "valid.csv",
            self.root / "reject.csv",
            self.root / "invalid.log"
        )

        self.assertEqual(
            result,
            {"accepted": 0, "rejected": 1, "total": 1}
        )

        with (self.root / "reject.csv").open(
            encoding="utf-8"
        ) as f:
            rejected = list(csv.DictReader(f))

        self.assertIn(
            "quantity must be greater than 0",
            rejected[0]["rejection_reason"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
