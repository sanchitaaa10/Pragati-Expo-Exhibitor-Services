"""Read-only, parameterized SQLite invoice tool with injection & privacy guards."""

import re
import sqlite3
from typing import Optional


SAMPLE_INVOICES = [
    ("EXH-1042", "Bharat Robotics Pvt Ltd", "Hall 2 - B14", 42500.0, 42500.0, 0.0, "PAID", "2026-11-18"),
    ("EXH-1088", "GreenVolt Solar LLP", "Hall 4 - D09", 68000.0, 40000.0, 28000.0, "PARTIAL_DUE", "2026-12-01"),
    ("EXH-1105", "Nirman CNC Tools", "Hall 5 - A02", 115000.0, 0.0, 115000.0, "UNPAID", "2026-12-05"),
    ("EXH-1201", "Aether Packaging Co", "Hall 1 - C21", 29500.0, 29500.0, 0.0, "PAID", "2026-11-25"),
]


class ReadOnlyInvoiceDB:
    """In-memory SQLite DB opened in read-only query mode via parameterized SQL."""

    def __init__(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE invoices (
                exhibitor_id TEXT PRIMARY KEY,
                company_name TEXT NOT NULL,
                stall_no TEXT NOT NULL,
                total_amount REAL NOT NULL,
                paid_amount REAL NOT NULL,
                balance_due REAL NOT NULL,
                status TEXT NOT NULL,
                due_date TEXT NOT NULL
            )
            """
        )
        cur.executemany("INSERT INTO invoices VALUES (?, ?, ?, ?, ?, ?, ?, ?)", SAMPLE_INVOICES)
        self.conn.commit()
        # Enforce read-only mode so even a buggy query cannot mutate data.
        self.conn.execute("PRAGMA query_only = ON;")

    @staticmethod
    def extract_exhibitor_id(text: str) -> Optional[str]:
        match = re.search(r"\bEXH-\d{4}\b", text.upper())
        return match.group(0) if match else None

    @staticmethod
    def is_safe_id(exhibitor_id: str) -> bool:
        return bool(re.fullmatch(r"EXH-\d{4}", exhibitor_id.upper()))

    def get_invoice(self, exhibitor_id: str) -> Optional[dict]:
        """Fetch a single exhibitor's invoice using parameterized SQL (no string concat)."""
        clean_id = exhibitor_id.strip().upper()
        if not self.is_safe_id(clean_id):
            raise ValueError("Invalid Exhibitor ID format. Expected EXH-XXXX.")

        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT exhibitor_id, company_name, stall_no, total_amount,
                   paid_amount, balance_due, status, due_date
            FROM invoices
            WHERE exhibitor_id = ?
            """,
            (clean_id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None
