"""Shared input validation for CSV and first-worksheet XLSX exports."""
import csv
from pathlib import Path


def read_table(path, required_columns):
    path = Path(path)
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.reader(handle))
    elif path.suffix.lower() == ".xlsx":
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise ValueError("Install openpyxl to read .xlsx files.") from exc
        workbook = load_workbook(path, read_only=True, data_only=False)
        try:
            rows = list(workbook.worksheets[0].iter_rows(values_only=True))
        finally:
            workbook.close()
    else:
        raise ValueError("Use a .csv or .xlsx file.")
    if not rows:
        raise ValueError(f"{path}: no header row")
    headers = [str(v).strip() if v is not None else "" for v in rows[0]]
    if any(not h for h in headers) or len(set(headers)) != len(headers):
        raise ValueError(f"{path}: blank or duplicate column names")
    absent = set(required_columns) - set(headers)
    if absent:
        raise ValueError(f"{path}: missing columns {sorted(absent)}")
    result = []
    for number, row in enumerate(rows[1:], 2):
        if all(v is None or str(v).strip() == "" for v in row):
            continue
        if len(row) != len(headers):
            raise ValueError(f"{path}: wrong number of fields on row {number}")
        record = {h: "" if v is None else str(v).strip() for h, v in zip(headers, row)}
        if any(record[h].startswith("=") for h in required_columns):
            raise ValueError(f"{path}: row {number} contains a formula; export values only")
        result.append(record)
    return result


def safe_cell(value):
    """Prevent a report opened in a spreadsheet from evaluating input strings."""
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_csv(path, columns, records):
    path = Path(path)
    # Do not overwrite inputs or previous reports by accident.
    with path.open("x", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        for record in records:
            writer.writerow({c: safe_cell(record.get(c, "")) for c in columns})
