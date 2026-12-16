import json 
from pathlib import Path 
import sqlite3
from pydantic import ValidationError

from config import DEFAULT_STOCK_TICKERS, DB_PATH
from ingest import get_stock_prices_AV, stockprices

db_path = Path(DB_PATH)
db_path.parent.mkdir(parents=True, exist_ok=True)

def pull_stock_prices(stock_tickers: list[str]) -> None:

    all_tickers = []
    cache_count = 0
    API_count = 0

    for ticker in stock_tickers:

        cache_data = Path(f"{ticker}.json")
        if cache_data.exists():
            with open(f"{ticker}.json", "r", encoding="utf-8") as f:
                AVdata = json.load(f)
            print(f"{ticker}: loaded from cache")
            cache_count += 1
        else:
            AVdata = get_stock_prices_AV(f"{ticker}")
            with open(f"{ticker}.json", "w", encoding="utf-8") as f:
                json.dump(AVdata, f, indent=4)
            print(f"{ticker}: loaded directly off API")
            API_count += 1
        
        print(f"{ticker}: {type(AVdata)}")
        print(f"{ticker}: {len(AVdata)}")

        all_tickers.append(ticker)

    print(f"total load off cache: {cache_count}")
    print(f"total load off API: {API_count}")
    print(f"total number of tickers avab: {len(all_tickers)}")
    print(all_tickers)


def pydantic_stocks(ticker: str) -> tuple[list[str], list[str]]:

        cache_path = Path(f"{ticker}.json")
        
        with open(cache_path, "r", encoding="utf-8") as f:
            loaded_data = json.load(f)

        cleaned_data = []
        bad_data = [] 

        for date, price in loaded_data.items():
            try:
                cleaned = stockprices(date=date, price=price["4. close"])   
                cleaned_data.append((cleaned.date, cleaned.price))
            except ValidationError as exe:
                bad_data.append((date, price))
                print(exe)

        print(f"{ticker} cleaned: {len(cleaned_data)}")
        print(f"{ticker} bad: {len(bad_data)}")

        return cleaned_data, bad_data

def insert_stock_DB(ticker: str, clean_data: list[tuple[str, float]]) -> None:

    rows = [(ticker, date, price) for date, price in clean_data]

    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS stocks (
                ticker TEXT,
                date TEXT NOT NULL,
                price REAL NOT NULL,
                PRIMARY KEY (ticker, date)
            )
        """)

        print(f"table for {ticker} successfully created in DB")

        cur.executemany(f"""
            INSERT INTO stocks (ticker, date, price)
            VALUES (?, ?, ?)
            ON CONFLICT(ticker, date) DO UPDATE SET
                price = excluded.price 
        """, rows)

    conn.close() 

def confirm_stock_inDB(ticker: str) -> list[tuple]:

    revert_list = []

    with sqlite3.connect(db_path) as conn:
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

