# storage.py - saving and loading orders in a CSV file
import csv
import os

import laundry

FILENAME = "orders.csv"
FIELDS = ("id", "customer", "service", "weight", "total", "status")


def _row_to_order(row):
    """Convert one CSV row to an order dictionary; raise ValueError if bad."""
    if len(row) != len(FIELDS):
        raise ValueError("wrong number of columns")
    order = {
        "id": int(row[0]),
        "customer": laundry.check_name(row[1]),
        "service": row[2],
        "weight": laundry.check_weight(row[3]),
        "total": float(row[4]),
        "status": row[5],
    }
    laundry.get_rate(order["service"])            # raises if the service is unknown
    if order["status"] not in laundry.STATUSES:
        raise ValueError("unknown status")
    return order


def load_orders(filename=FILENAME):
    """Return (orders, skipped). A missing file gives ([], []).

    skipped is a list of messages, one for each unreadable line.
    """
    orders = []
    skipped = []
    try:
        with open(filename, "r", newline="", encoding="utf-8") as file:
            for line_number, row in enumerate(csv.reader(file), start=1):
                if not row or tuple(row) == FIELDS:   # blank line or header
                    continue
                try:
                    orders.append(_row_to_order(row))
                except ValueError as error:
                    skipped.append(f"line {line_number} ({error})")
    except FileNotFoundError:
        return [], []
    return orders, skipped


def save_orders(orders, filename=FILENAME):
    """Rewrite the whole file. Writes to a temporary file first so that a
    failure half-way never destroys the existing data."""
    temp_name = filename + ".tmp"
    with open(temp_name, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        for order in orders:
            writer.writerow([order[field] for field in FIELDS])
    os.replace(temp_name, filename)
