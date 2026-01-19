import sqlite3
from datetime import datetime


class Database:
    def __init__(self):
        self.conn = sqlite3.connect("../warehouse.db", check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                created_date TEXT NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                created_date TEXT NOT NULL
            )
        ''')

        self.conn.commit()

    def get_all_products(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY created_date DESC")
        return cursor.fetchall()

    def add_product(self, name, category, quantity, price):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO products (name, category, quantity, price, created_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, category, quantity, price, datetime.now().strftime("%H:%M %d.%m.%Y")))
        self.conn.commit()
        return cursor.lastrowid

    def update_product(self, product_id, name, category, quantity, price):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE products 
            SET name=?, category=?, quantity=?, price=?
            WHERE id=?
        ''', (name, category, quantity, price, product_id))
        self.conn.commit()

    def delete_product(self, product_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
        self.conn.commit()

    def search_products(self, query):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM products 
            WHERE name LIKE ? OR category LIKE ?
            ORDER BY created_date DESC
        ''', (f'%{query}%', f'%{query}%'))
        return cursor.fetchall()
