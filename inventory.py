"""Database layer of the Inventory Stock Tracker (uses built-in SQLite)."""
import csv
import sqlite3
from datetime import datetime


class Inventory:
    def __init__(self, db_name="inventory.db"):
        self.db = sqlite3.connect(db_name)
        self.db.execute("""CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity >= 0),
            price REAL NOT NULL CHECK(price >= 0),
            reorder_level INTEGER NOT NULL CHECK(reorder_level >= 0))""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            date TEXT NOT NULL)""")
        self.db.commit()

    def _log(self, name, kind, quantity):
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.db.execute(
            "INSERT INTO transactions(product_name, type, quantity, date) "
            "VALUES(?,?,?,?)", (name, kind, quantity, now))

    def get(self, product_id):
        row = self.db.execute(
            "SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
        if row is None:
            raise ValueError("Product ID not found")
        return row

    def add_product(self, name, category, quantity, price, reorder_level):
        name, category = name.strip(), category.strip()
        if not name or not category:
            raise ValueError("Name and category cannot be empty")
        if quantity < 0 or price < 0 or reorder_level < 0:
            raise ValueError("Values cannot be negative")
        try:
            with self.db:
                cur = self.db.execute(
                    "INSERT INTO products"
                    "(name, category, quantity, price, reorder_level) "
                    "VALUES(?,?,?,?,?)",
                    (name, category, quantity, price, reorder_level))
                self._log(name, "ADDED", quantity)
        except sqlite3.IntegrityError:
            raise ValueError("A product with this name already exists")
        return cur.lastrowid

    def change_stock(self, product_id, change):
        """Positive change = stock in, negative change = stock out."""
        _, name, _, quantity, _, _ = self.get(product_id)
        if change == 0:
            raise ValueError("Quantity must be more than zero")
        if quantity + change < 0:
            raise ValueError(f"Not enough stock (only {quantity} available)")
        with self.db:
            self.db.execute("UPDATE products SET quantity=? WHERE id=?",
                            (quantity + change, product_id))
            self._log(name, "IN" if change > 0 else "OUT", abs(change))

    def update_price(self, product_id, price):
        self.get(product_id)
        if price < 0:
            raise ValueError("Price cannot be negative")
        with self.db:
            self.db.execute("UPDATE products SET price=? WHERE id=?",
                            (price, product_id))

    def delete_product(self, product_id):
        row = self.get(product_id)
        with self.db:
            self.db.execute("DELETE FROM products WHERE id=?", (product_id,))
            self._log(row[1], "DELETED", row[3])

    def all_products(self):
        return self.db.execute("SELECT * FROM products ORDER BY id").fetchall()

    def search(self, text):
        like = f"%{text.strip()}%"
        return self.db.execute(
            "SELECT * FROM products WHERE name LIKE ? OR category LIKE ? "
            "ORDER BY id", (like, like)).fetchall()

    def low_stock(self):
        return self.db.execute(
            "SELECT * FROM products WHERE quantity <= reorder_level "
            "ORDER BY quantity").fetchall()

    def total_value(self):
        return self.db.execute(
            "SELECT COALESCE(SUM(quantity * price), 0) FROM products"
        ).fetchone()[0]

    def history(self, limit=10):
        return self.db.execute(
            "SELECT product_name, type, quantity, date FROM transactions "
            "ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

    def export_csv(self, filename="stock_report.csv"):
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Category", "Quantity",
                             "Price", "Reorder Level"])
            writer.writerows(self.all_products())
        return filename

    def close(self):
        self.db.close()
