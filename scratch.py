#scratch, to be deleted later

import os 
import requests
import json
from pathlib import Path 

ALPHAVANTAGE_KEY = "9IIJGQDRMG1UVI7U"

def get_stock_prices_AV(ticker: str) -> dict:

    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_WEEKLY&symbol={ticker}&apikey={ALPHAVANTAGE_KEY}'
    r = requests.get(url)
    data = r.json()
    return data['Weekly Time Series']

def pull_stock_prices():

    ticker = "AAPL"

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

pull_stock_prices()