"""Shared CSV serialization for evaluation and analysis reports."""
import csv


def csv_rows(path, rows):
    """Write report rows in column order, marking missing values as NA."""
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({key: ("NA" if value is None else value) for key, value in row.items()} for row in rows)
