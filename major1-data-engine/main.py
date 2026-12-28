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

    for ticker in tickers:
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

    good_ticker = []
    bad_ticker = []

    print("~~~~ STOCK AUDIT ~~~~")
    for ticker in tickers:
        print(f"{ticker}:")
        cached_PATH = CACHE_DIR / f"{ticker}.json"
        
        try:
            with open(cached_PATH, "r", encoding="utf-8") as f:
                cached_return = json.load(f)
            returned_list = confirm_stock_inDB(ticker)

            len_return = len(returned_list)

            if len_return <= 1:
                raise ValueError("data from database is <= 1")

            len_cached = len(cached_return)
            percent_diff = (abs(len_cached-len_return))/len_return

            print(f"    first entry: {returned_list[0]}")
            print(f"    last entry: {returned_list[-1]}")
            print(f"    DB has {len_return} entries, cached JSON has {len_cached}, diff: {percent_diff:.2%}")    

            if percent_diff > 0.025:
                raise ValueError ("diff between DB and cacheJSON is greater than 2.5%")
        except ValueError as exe:
            print(exe)
            bad_ticker.append(ticker)
        except Exception as exe:
            print(f"{ticker} failed to be extracted from database")
            print(f"{ticker} has an error of {type(exe)}, {exe}")
            bad_ticker.append(ticker)
        else:
            good_ticker.append(ticker)

    print()
    print(f"audit passed: {len(good_ticker)} out of {len(tickers)}")
    print(f"good tickers: {good_ticker}")
    print(f"bad tickers: {bad_ticker}")

def FRED_audit(series: list) -> None:

    FRED_good = []
    FRED_bad = []
    print(f"~~~~FRED AUDIT~~~~")

    for each in series:
        print(f"{each}:")
   
        cache_path = CACHE_DIR / f"FRED{each}.json"
        
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cached_data = json.load(f)
            DB_data = confirm_FRED_inDB(each)

            cache_skipped = 0
            for data in cached_data:
                if data['value'] == ".":
                    cache_skipped += 1

            len_DB_data = len(DB_data)
            len_cache_data = len(cached_data) - cache_skipped

            print(f"    DB length: {len_DB_data}")
            print(f"    cache length: {len_cache_data}")
            print(f"    cache delibrately skipped: {cache_skipped}")

            if len_DB_data < 1:
                raise ValueError("database have problems")

            diff = abs(len_DB_data-len_cache_data)/len_cache_data
            if diff > 0.025:
                raise ValueError("diff between DB and cache > 2.5%")
            FRED_good.append(each)

            print(f"    first entry: {DB_data[0]}")
            print(f"    last entry: {DB_data[-1]}")
            print(f"    DB has {len_DB_data} entires, cached JSON has {len_cache_data} entries, diff: {diff:.2f}")

        except ValueError as exe:
            print(f"bad: {each}, {type(exe)}: {exe}")
            FRED_bad.append(each)
        except Exception as exe:
            print(f"bad: {each}, {type(exe)}: {exe}")
            FRED_bad.append(each)

    print()
    print(f"audit passed: {len(FRED_good)} out of {len(series)}")
    print(f"good tickers: {FRED_good}")
    print(f"bad tickers: {FRED_bad}")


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
        FRED_audit(DEFAULT_FRED_SERIES)
        return 

    if args.mode == 'backfill':
        stock_full_pipeline(DEFAULT_STOCK_TICKERS, True)
        FRED_full_pipeline(DEFAULT_FRED_SERIES, True)
    elif args.mode == 'update':
        stock_full_pipeline(DEFAULT_STOCK_TICKERS, False)
        FRED_full_pipeline(DEFAULT_FRED_SERIES, False) 


if __name__ == "__main__":
    main()