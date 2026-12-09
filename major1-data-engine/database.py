import sqlite3
from config import DEFAULT_STOCK_TICKERS, DEFAULT_FRED_SERIES, DB_PATH 

DB = DB_PATH

def init_db() -> None:
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stocks (
                date TEXT NOT NULL,
                ticker TEXT NOT NULL,
                price REAL NOT NULL,
                PRIMARY KEY (ticker, date)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fred (
                date TEXT NOT NULL,
                indicator TEXT NOT NULL,
                value REAL NOT NULL,
                PRIMARY KEY (date, indicator)
            )
        """)

def insert_FRED_table(clean_fred: list) -> None:

    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.executemany("""
            INSERT INTO fred (date, indicator, value)
            VALUES (?, ?, ?)
            ON CONFLICT (date, indicator)
            DO UPDATE SET value = excluded.value
        """, clean_fred)

def insert_stock_table(clean_stock: list) -> None:

    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.executemany("""
            INSERT INTO stocks (date, ticker, price)
            VALUES (?, ?, ?)
            ON CONFLICT (ticker, date)
            DO UPDATE SET price = excluded.price; 
        """, clean_stock)

