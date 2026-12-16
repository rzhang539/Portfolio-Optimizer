import requests
import time 
import json 
from pathlib import Path 

from config import ALPHAVANTAGE_KEY, CACHE_DIR


def get_stock_prices_AV(ticker: str) -> dict:

    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_WEEKLY&symbol={ticker}&apikey={ALPHAVANTAGE_KEY}'
    r = requests.get(url)
    r.raise_for_status()
    time.sleep(5)
    data = r.json()
    return data


def pull_stock_prices(ticker: list[str]) -> list[dict]:

    cache_path = CACHE_DIR / f"{ticker}.json"
    if cache_path.exists():
        with open(cache_path, "r", encoding="utf-8") as f:
            AVdata = json.load(f)
        print(f"{ticker}: loaded from cache")
    else:
        AVdata = get_stock_prices_AV(f"{ticker}")
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(AVdata, f, indent=4)
        print(f"{ticker}: loaded directly off API")

    return AVdata 


AAPL = get_stock_prices_AV("AAPL")
print(AAPL)