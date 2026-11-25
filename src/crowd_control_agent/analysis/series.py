"""Measured integer time series from native pedestrian archives."""
import csv
from itertools import groupby


def records(path):
    with path.open(encoding="utf8",newline="") as stream:
        return [{k:int(v) for k,v in row.items()} for row in csv.DictReader(stream)]


def longest(flags):
    return max((sum(1 for _ in items) for yes,items in groupby(flags) if yes),default=0)
