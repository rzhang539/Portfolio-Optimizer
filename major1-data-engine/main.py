from pipeline import pydantic_stocks, pydantic_FRED
from database import init_db, insert_FRED_table, confirm_FRED_inDB, insert_stock_table, confirm_stock_inDB, delete_table_DB
from ingest import pull_stock_prices, pull_FRED_data
from config import DEFAULT_STOCK_TICKERS, DEFAULT_FRED_SERIES, ensure_dirs, CACHE_DIR

import requests
import argparse 
import json 

def stock_full_pipeline(tickers: list, cache: bool) -> None:

    cleaned = []
    bad = []
    good_ticker = []
    bad_ticker = []

    for ticker in tickers[:2]:
        try:
            raw = pull_stock_prices(ticker, cache)
            cleaned, bad = pydantic_stocks(ticker, raw)
            insert_stock_table(cleaned)
        except requests.exceptions.RequestException as exe:
            print(f"{ticker} failed, request error: {exe}")
            bad_ticker.append(ticker)
        except ValueError as exe:
            print(f"{ticker} failed, {exe}")
            bad_ticker.append(ticker)
        except Exception as exe:
            bad_ticker.append(ticker)
            print(f"{ticker} failed: {type(exe)}: {exe}")          
        else:
            good_ticker.append(ticker)

    if cache:        
        print("\n" + f"successfully backfilled {len(good_ticker)} out of {len(tickers)}")
    else:
        print("\n" + f"successfully updated {len(good_ticker)} out of {len(tickers)}")
    print(f"bad tickers: {bad_ticker}" + "\n")

def FRED_full_pipeline(tickers: list, use_cache: bool) -> None:

    good_FRED = []
    bad_FRED = []

    for ticker in tickers:
        try: 
            raw = pull_FRED_data(ticker, use_cache)
            good_data, bad_data = pydantic_FRED(ticker, raw)
            insert_FRED_table(good_data)
        except requests.exceptions.RequestException as exe:
            print(f"{ticker} failed to request, {type(exe)}: {exe}")
            bad_FRED.append(ticker)
        except ValueError as exe:
            print(f"{ticker} failed, {exe}")
            bad_FRED.append(ticker)
        except Exception as exe:
            print(f"{ticker} failed the pipeline, {type(exe)} : {exe}")
            bad_FRED.append(ticker)
        else:
            good_FRED.append(ticker)

    if use_cache:
        print("\n" + f"successfully backfilled {len(good_FRED)} out of {len(tickers)}")
    else:
        print("\n" + f"successfully updated {len(good_FRED)} out of {len(tickers)}")
    print(f"bad FREDs: {bad_FRED}" + "\n")

def stock_audit(tickers: list) -> None:

    print("~~~~ STOCK AUDIT ~~~~")
    for ticker in tickers:
        print(f"{ticker}:")
        cached_PATH = CACHE_DIR / f"{ticker}.json"

        with open(cached_PATH, "r", encoding="utf-8") as f:
            cached_return = json.load(f)
        
        try:
            returned_list = confirm_stock_inDB(ticker)
            print(f"    first entry: {returned_list[0]}")
            print(f"    last entry: {returned_list[-1]}")
            print(f"    DB has {len(returned_list)} entries, cached JSON has {len(cached_return)}")        
        except Exception as exe:
            print(f"{ticker} failed to be extracted from database")
            print(f"{ticker} has an error of {type(exe)}, {exe}")


def main():

    #assure the dirs are up, creates DB
    ensure_dirs()
    init_db()

    #argparser - backfill by default
    parser = argparse.ArgumentParser(description="Whether to Backfill or Update")
    parser.add_argument("--mode", default='backfill', choices=['backfill', 'update'])
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()

    if args.audit == True:
        stock_audit(DEFAULT_STOCK_TICKERS)
        # FRED_audit(DEFAULT_FRED_SERIES)
        return 

    if args.mode == 'backfill':
        stock_full_pipeline(DEFAULT_STOCK_TICKERS, True)
        FRED_full_pipeline(DEFAULT_FRED_SERIES, True)
    elif args.mode == 'update':
        stock_full_pipeline(DEFAULT_STOCK_TICKERS, False)
        FRED_full_pipeline(DEFAULT_FRED_SERIES, False) 


if __name__ == "__main__":
    main()