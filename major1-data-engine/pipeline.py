import json 
from pathlib import Path 
from pydantic import ValidationError

from config import DEFAULT_STOCK_TICKERS
from ingest import get_stock_prices_AV, stockprices

def pull_stock_prices():

    for ticker in DEFAULT_STOCK_TICKERS[:5]:

        cache_data = Path(f"{ticker}.json")
        if cache_data.exists():
            with open(f"{ticker}.json", "r", encoding="utf-8") as f:
                AVdata = json.load(f)
            print(f"{ticker}: loaded from cache")
        else:
            AVdata = get_stock_prices_AV(f"{ticker}")
            with open(f"{ticker}.json", "w", encoding="utf-8") as f:
                json.dump(AVdata, f, indent=4)
            print(f"{ticker}: loaded directly off API")
        
        print(f"{ticker}: {type(AVdata)}")
        print(f"{ticker}: {len(AVdata)}")


def pydantic_stocks():
    for ticker in DEFAULT_STOCK_TICKERS[:5]:
        cache_path = Path(f"{ticker}.json")
        
        with open(cache_path, "r", encoding="utf-8") as f:
            loaded_data = json.load(f)

        cleaned_data = []
        bad_data = [] 


        for date, price in loaded_data.items():
            try:
                cleaned_date, cleaned_price = stockprices(date=date, price=price["4. close"])   
                cleaned_data.append((cleaned_date, cleaned_price))
            except ValidationError as exe:
                bad_data.append((date, price))
                print(exe)

        print(f"{ticker} cleaned: {len(cleaned_data)}")
        print(f"{ticker} bad: {len(bad_data)}")

