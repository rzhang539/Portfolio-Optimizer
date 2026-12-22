from pipeline import pydantic_stocks, pydantic_FRED
from database import init_db, insert_FRED_table, confirm_FRED_inDB, insert_stock_table, confirm_stock_inDB, delete_table_DB
from ingest import pull_stock_prices, pull_FRED_data
from config import DEFAULT_STOCK_TICKERS, DEFAULT_FRED_SERIES, ensure_dirs, CACHE_DIR

import requests
import argparse 

def stock_full_pipeline(tickers: list, cache: bool) -> None:

    cleaned = []
    bad = []
    good_ticker = []
    bad_ticker = []

    for ticker in tickers:
        try:
            raw = pull_stock_prices(ticker, cache)
            cleaned, bad = pydantic_stocks(ticker, raw)
            insert_stock_table(cleaned)
        except requests.exceptions.RequestException as exe:
            print(f"request error: {exe}")
            bad_ticker.append(ticker)
        except Exception as exe:
            bad_ticker.append(ticker)
            # print(exe)          
        else:
            good_ticker.append(ticker)
            
    print(f"successfully backfilled {len(good_ticker)} out of {len(DEFAULT_STOCK_TICKERS)}")

def main():

    #assure the dirs are up, creates DB
    ensure_dirs()
    init_db()

    #parser 
    parser = argparse.ArgumentParser(description="Whether to Backfill or Update")
    parser.add_argument("--mode", default='backfill', choices=['backfill', 'update'])
    args = parser.parse_args()

    if args.mode == 'backfill':
        stock_full_pipeline(DEFAULT_STOCK_TICKERS, True)
    elif args.mode == 'update':
        stock_full_pipeline(DEFAULT_STOCK_TICKERS, False)

    # if any tickers are bad
    # bad_ticker = []
    # good_ticker = []

    # for ticker in DEFAULT_STOCK_TICKERS[:10]:
    #     try:
    #         raw = pull_stock_prices(ticker)
    #         clean, bad = pydantic_stocks(ticker, raw)
    #         print(f"ticker: {ticker} - clean: {len(clean)} - bad: {len(bad)}")
            
    #         insert_stock_table(clean)
    #         confirm = confirm_stock_inDB(ticker)
    #         print(f"{ticker} has {len(confirm)} entries in DB")
    #     except requests.exceptions.RequestException as exe:
    #         print(f"request error: {exe}")
    #         bad_ticker.append(ticker)
    #     except Exception as exe:
    #         bad_ticker.append(ticker)
    #         print(f"{ticker} failed: {type(exe).__name__}: {exe}")
    #     else:
    #         good_ticker.append(ticker)

    # print(f"# good ticker: {len(good_ticker)}")
    # print(f"{good_ticker}")
    # print(f"bad ticker: {bad_ticker}")

    #FRED Data

    # bad_FRED = []
    # good_FRED = []

    # for ticker in DEFAULT_FRED_SERIES[:2]:
    #     try:
    #         raw = pull_FRED_data(ticker)
    #         cleaned_data, bad_data = pydantic_FRED(ticker, raw)
    #         print(f"  for {ticker}")
    #         print(f"     cleaned: {len(cleaned_data)}")
    #         print(f"     bad: {len(bad_data)}")
    #         insert_FRED_table(cleaned_data)
    #         from_DB = confirm_FRED_inDB(ticker)
    #         print(f"     reverted from DB: {len(from_DB)}")
    #     except requests.exceptions.RequestException as exe:    
    #         print(exe)
    #         bad_FRED.append(ticker)
    #     except Exception as exe:
    #         bad_FRED.append(ticker)
    #         print(exe)
    #     else:
    #         good_FRED.append(ticker)

    # print(f"number of good FRED: {len(good_FRED)}")
    # print(good_FRED)
    # print(f"bad FRED: {bad_FRED}")


if __name__ == "__main__":
    main()