"""Convenience entry point for the SWYNEX invoice CSV task."""
from pathlib import Path
from src.invoice_parser import process_csv

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    result = process_csv(ROOT / "data" / "practice-data.csv",
                         ROOT / "output" / "processed-invoices.csv",
                         ROOT / "output" / "rejected-rows.csv",
                         ROOT / "logs" / "parser.log")
    print(f"Completed: {result['accepted']} accepted, {result['rejected']} rejected.")
