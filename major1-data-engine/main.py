from pipeline import pydantic_stocks
from database import init_db, insert_FRED_table, insert_stock_table, confirm_stock_inDB, delete_table_DB
from ingest import pull_stock_prices
from config import DEFAULT_STOCK_TICKERS, DEFAULT_FRED_SERIES, ensure_dirs

def main():

    #assure the dirs are up
    ensure_dirs()

    #if any tickers are bad
    bad_ticker = []

    init_db()
    for ticker in DEFAULT_STOCK_TICKERS:
        try:
            raw = pull_stock_prices(ticker)
            clean, bad = pydantic_stocks(raw)
            print(f"ticker: {ticker} - clean: {len(clean)} - bad: {len(bad)}")
            insert_stock_table(ticker, clean)
            confirm = confirm_stock_inDB(ticker)
            print(f"{ticker} has {len(confirm)} entries in DB")
        except:
            bad_ticker.append(ticker)
            print(f"{ticker} has problems")




   

if __name__ == "__main__":
    main()