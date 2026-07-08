import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "pharmacy.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            stock INTEGER NOT NULL,
            price REAL NOT NULL,
            expiry TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            sale_date TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            subtotal REAL NOT NULL,
            tax REAL NOT NULL,
            grand_total REAL NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            medicine_id INTEGER NOT NULL,
            medicine_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY(invoice_id) REFERENCES invoices(id)
        )
        """
    )
    conn.commit()
    conn.close()


def seed_data():
    conn = get_connection()
    medicine_count = conn.execute("SELECT COUNT(*) FROM medicines").fetchone()[0]
    sales_count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]

    if medicine_count == 0:
        conn.executemany(
            "INSERT INTO medicines (name, category, stock, price, expiry) VALUES (?, ?, ?, ?, ?)",
            [
                ("Paracetamol", "Analgesic", 150, 5.0, "2026-10-01"),
                ("Amoxicillin", "Antibiotic", 45, 12.5, "2026-08-20"),
                ("Cetirizine", "Antihistamine", 80, 8.0, "2026-12-15"),
                ("Omeprazole", "Antacid", 30, 15.0, "2026-09-10"),
            ],
        )

    if sales_count == 0:
        conn.executemany(
            "INSERT INTO sales (medicine_name, quantity, price, sale_date) VALUES (?, ?, ?, ?)",
            [
                ("Paracetamol", 20, 100.0, "2026-01-01"),
                ("Amoxicillin", 8, 100.0, "2026-01-02"),
                ("Cetirizine", 12, 96.0, "2026-01-03"),
                ("Omeprazole", 5, 75.0, "2026-01-04"),
            ],
        )

    conn.commit()
    conn.close()
