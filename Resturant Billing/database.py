import sqlite3

class Database:
    def __init__(self, db_name='restaurant.db'):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                mode TEXT,
                items TEXT,
                total REAL,
                tax REAL,
                discount REAL,
                grand_total REAL,
                payment_method TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                price REAL
            )
        ''')
        self.conn.commit()

    def get_menu_items(self):
        cursor = self.conn.cursor()
        cursor.execute('SELECT name, price FROM menu')
        return cursor.fetchall()

    def add_transaction(self, transaction_data):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO transactions (date, mode, items, total, tax, discount, grand_total, payment_method)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', transaction_data)
        self.conn.commit()

    def get_all_transactions(self):
        import pandas as pd
        return pd.read_sql_query('SELECT * FROM transactions', self.conn)

    def close(self):
        self.conn.close()

def seed_menu(db):
    menu = [
        ('Burger', 50),
        ('Pizza', 150),
        ('Pasta', 100),
        ('Salad', 70),
        ('Soda', 20),
        ('Coffee', 30)
    ]
    existing_items = db.get_menu_items()
    if not existing_items:
        cursor = db.conn.cursor()
        cursor.executemany('INSERT INTO menu (name, price) VALUES (?, ?)', menu)
        db.conn.commit()