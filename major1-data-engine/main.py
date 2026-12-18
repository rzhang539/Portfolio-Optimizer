from pipeline import pydantic_stocks, pydantic_FRED
from database import init_db, insert_FRED_table, confirm_FRED_inDB, insert_stock_table, confirm_stock_inDB, delete_table_DB
from ingest import pull_stock_prices, pull_FRED_data
from config import DEFAULT_STOCK_TICKERS, DEFAULT_FRED_SERIES, ensure_dirs

import requests
import pprint

def main():

    #assure the dirs are up
    ensure_dirs()

    #if any tickers are bad
    # bad_ticker = []
    # good_ticker = []

    # init_db()
    # for ticker in DEFAULT_STOCK_TICKERS[:10]:
    #     try:
    #         raw = pull_stock_prices(ticker)
    #         clean, bad = pydantic_stocks(raw)
    #         print(f"ticker: {ticker} - clean: {len(clean)} - bad: {len(bad)}")
            
    #         insert_stock_table(ticker, clean)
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

    bad_FRED = []
    good_FRED = []

    for ticker in DEFAULT_FRED_SERIES[:2]:
        try:
            raw = pull_FRED_data(ticker)
            cleaned_data, bad_data = pydantic_FRED(raw)
            print(f"  for {ticker}")
            print(f"     cleaned: {len(cleaned_data)}")
            print(f"     bad: {len(bad_data)}")
            insert_FRED_table(ticker, cleaned_data)
            from_DB = confirm_FRED_inDB(ticker)
            print(f"     reverted from DB: {len(from_DB)}")
        except requests.exceptions.RequestException as exe:    
            print(exe)
            bad_FRED.append(ticker)
        except Exception as exe:
            bad_FRED.append(ticker)
            print(exe)
        else:
            good_FRED.append(ticker)

    print(f"number of good FRED: {len(good_FRED)}")
    print(good_FRED)
    print(f"bad FRED: {bad_FRED}")
    
    print(type(cleaned_data))
    print(len(cleaned_data))

    for xyz in cleaned_data[:3]:
        print(xyz)
        print(type(xyz))


   

if __name__ == "__main__":
    main()