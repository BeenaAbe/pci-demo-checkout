"""
orders_repository.py
Stores paid orders in a small SQLite database (added for the LogRite demo).
No logging on purpose: LogRite's PCI scan should find the missing audit logs.
"""
import os
import sqlite3
from datetime import datetime, timezone

DB_PATH = os.getenv('ORDERS_DB', '/tmp/orders.db')


class OrdersRepository:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_schema()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self):
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS orders (
                       session_id     TEXT PRIMARY KEY,
                       customer_email TEXT,
                       amount_total   INTEGER,
                       currency       TEXT,
                       payment_status TEXT,
                       created_at     TEXT
                   )"""
            )

    def save_order(self, session):
        details = session.get('customer_details') or {}
        with self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO orders
                   (session_id, customer_email, amount_total, currency, payment_status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    session['id'],
                    details.get('email'),
                    session.get('amount_total'),
                    session.get('currency'),
                    session.get('payment_status'),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def get_order(self, session_id):
        with self._connect() as conn:
            row = conn.execute('SELECT * FROM orders WHERE session_id = ?', (session_id,)).fetchone()
            return dict(row) if row else None

    def list_orders(self):
        with self._connect() as conn:
            rows = conn.execute('SELECT * FROM orders ORDER BY created_at DESC').fetchall()
            return [dict(r) for r in rows]

    def delete_order(self, session_id):
        with self._connect() as conn:
            conn.execute('DELETE FROM orders WHERE session_id = ?', (session_id,))
