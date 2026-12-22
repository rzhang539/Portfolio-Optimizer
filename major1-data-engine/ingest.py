import requests
import time 
import json 

from config import ALPHAVANTAGE_KEY, CACHE_DIR, FRED_API_KEY


def get_stock_prices_AV(ticker: str) -> dict:

    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_WEEKLY&symbol={ticker}&apikey={ALPHAVANTAGE_KEY}'
    r = requests.get(url)
    r.raise_for_status()
    time.sleep(5)
    data = r.json()
    return data['Weekly Time Series']


def pull_stock_prices(ticker: str, use_cache: bool) -> dict:

    if use_cache: 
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
    else:
        AVdata = get_stock_prices_AV(f"{ticker}")
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(AVdata, f, indent=4)
        print(f"{ticker}: loaded directly off API")        

    return AVdata 

def get_FRED_data (ticker: str) -> dict:

    url = f"https://api.stlouisfed.org/fred/series/observations?series_id={ticker}&api_key={FRED_API_KEY}&file_type=json"
    r = requests.get(url)
    r.raise_for_status()
    time.sleep(5)
    data = r.json()
    return data['observations']

def pull_FRED_data(ticker: str) -> dict: 

    cache_path = CACHE_DIR / f"FRED{ticker}.json"
    if cache_path.exists():
        with open(cache_path, "r", encoding="utf-8") as f:
            FREDData = json.load(f)
        print(f"loaded {ticker} from cache")
    else:
        FREDData = get_FRED_data(ticker)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(FREDData, f, indent=4)
        print(f"loaded {ticker} off API")

    return FREDData 
