# SWYNEX Technologies — Python Developer Internship, Task 01
## Project: Invoice Processing (Simulated)

### Objective
Read the supplied synthetic invoice CSV, validate each row using explicit conversions, calculate invoice amounts, and log malformed rows.

### Input files
- `data/practice-data.csv` — supplied synthetic invoice dataset (160 rows).
- `data/data-dictionary.csv` — supplied field descriptions.
- `data/mock-input.json` — supplied JSON example data.
- `data/validation-template.csv` — supplied validation template.

### Tools
- Python 3.9+
- Python standard library: `csv`, `datetime`, `decimal`, `logging`, `pathlib`, `unittest`
- No external packages are required.

### Run
From the project root:
```bash
python main.py
```
Outputs are written to:
- `output/processed-invoices.csv`
- `output/rejected-rows.csv`
- `logs/parser.log`

Run validation tests:
```bash
python -m unittest discover -s tests -v
```

### Explicit types and validation
- `invoice_id`: string (preserved as text)
- `date`: strict ISO `YYYY-MM-DD` parsed as a date
- `customer_code`: string
- `quantity`: integer greater than zero
- `unit_price`: finite decimal, zero or greater
- `tax_rate`: finite decimal between 0 and 100 inclusive

Valid rows receive calculated `subtotal`, `tax_amount`, and `total` fields. Monetary calculations use `Decimal` and round to two decimal places using `ROUND_HALF_UP`. Invalid rows are written to the rejected output with source line and rejection reason; the log records the rejection.

### Assumptions and decisions
1. Tax rate values are percentages (for example, `15` means 15%).
2. Quantity must be a positive whole number.
3. Unit prices may be zero but cannot be negative.
4. Tax rates may range from 0 through 100.
5. No currency is specified in the supplied data, so amounts are not assigned a currency symbol.
6. Each CSV data row is handled independently; valid rows are retained and malformed rows are quarantined.
7. The original supplied input is never overwritten.
8. Invoice identifiers are treated as text to preserve their format.

### Validation evidence
The three cases are recorded in `tests/validation-results.csv` and can be reproduced with the unittest command:
- T01 normal supplied input: 160 accepted, 0 rejected.
- T02 missing input path: `FileNotFoundError` is raised.
- T03 constraint violation: quantity `0` is rejected with an explicit reason.

### Limitations
- This is a simulated CSV parser, not a production accounting or tax system.
- It does not verify invoice uniqueness, customer existence, tax jurisdiction, currency, or business-specific tax rules.
- It does not read PDF/image invoices or connect to external systems.
- The supplied practice dataset contains well-formed rows; invalid data is introduced only in an isolated test fixture for T03.

### Data and privacy
All supplied practice data is synthetic. No real customer records, credentials, or API keys are included.
