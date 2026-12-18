import sqlite3
from sqlite3 import OperationalError
from config import DEFAULT_STOCK_TICKERS, DEFAULT_FRED_SERIES, DB_PATH 

DB = DB_PATH

def init_db() -> None:
    
    conn = sqlite3.connect(DB) 
    
    try:
        with conn:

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

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sec13f (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fund TEXT NOT NULL,
                    cik INTEGER NOT NULL,
                    accession TEXT NOT NULL,
                    form TEXT NOT NULL,   
                    date TEXT NOT NULL,
                    period TEXT,
                    nameofissuer TEXT NOT NULL,            
                    cusip TEXT NOT NULL,                
                    titleofclass TEXT NOT NULL,
                    shares REAL NOT NULL,
                    putcall TEXT,
                    value REAL NOT NULL,
                    UNIQUE (accession, nameofissuer, titleofclass, putcall)
                )
            """)
    finally:
        conn.close()

def delete_table_DB(table_name: str) -> None:

    t_name = table_name 

    conn = sqlite3.connect(DB)
    try:
        with conn:
            cur = conn.cursor()
            cur.execute(f"""
                DROP TABLE {t_name}
            """)
            print(f"{table_name} table dropped in DB")
    except OperationalError as exe:
        print(f"failed to delete {table_name} table in DB")
        print(exe)
    finally:
        conn.close()
    

def insert_FRED_table(ticker: str, clean_fred: list) -> None:

    rows = [(d.date, ticker, d.value) for d in clean_fred]

    conn = sqlite3.connect(DB)
    try:
        with conn:
            cursor = conn.cursor()
            cursor.executemany("""
                INSERT INTO fred (date, indicator, value)
                VALUES (?, ?, ?)
                ON CONFLICT (date, indicator)
                DO UPDATE SET value = excluded.value
            """, rows)
    finally:
        conn.close() 

def confirm_FRED_inDB(ticker: str) -> list[tuple]:

    conn = sqlite3.connect(DB)
    try:
        with conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT *
                FROM fred
                WHERE indicator = ?
            """, (ticker,))
            revert = cur.fetchall()
    finally:
        conn.close() 

    return revert

def insert_stock_table(ticker: str, clean_stock: list) -> None:

    rows = [(ticker, date, price) for date, price in clean_stock]

    conn = sqlite3.connect(DB)
    try:
        with conn:
            cursor = conn.cursor()
            cursor.executemany("""
                INSERT INTO stocks (ticker, date, price)
                VALUES (?, ?, ?)
                ON CONFLICT (ticker, date)
                DO UPDATE SET price = excluded.price; 
            """, rows)
    finally:
        conn.close()

def confirm_stock_inDB(ticker: str) -> list[tuple]:

    revert_list = []

    with sqlite3.connect(DB) as conn:
        cur = conn.cursor()
        cur.execute(f"""
            SELECT *
            FROM stocks
            WHERE ticker = ?;
        """, (ticker, ),
        )
        revert_list = cur.fetchall()
    conn.close()

    return revert_list    

    