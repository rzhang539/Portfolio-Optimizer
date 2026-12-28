import requests
import time 
import json 
import pprint
from pathlib import Path

from config import ALPHAVANTAGE_KEY, ALPHAVANTAGE_KEY_OLD, CACHE_DIR, FRED_API_KEY


def get_stock_prices_AV(ticker: str) -> dict:

    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_WEEKLY_ADJUSTED&symbol={ticker}&apikey={ALPHAVANTAGE_KEY}'
    r = requests.get(url)
    r.raise_for_status()
    time.sleep(5)
    data = r.json()
    keys = data.keys()
    
    if ['Weekly Adjusted Time Series'] in keys:
        return data['Weekly Adjusted Time Series']
    else: 
        raise ValueError(f"{data}")

def pull_stock_prices(ticker: str, use_cache: bool) -> dict:

    cache_path = CACHE_DIR / f"{ticker}.json"
    if use_cache: 
        if cache_path.exists():
            with open(cache_path, "r", encoding="utf-8") as f:
                AVdata = json.load(f)
            print(f"{ticker}: loaded from cache")
            return AVdata
        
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

def pull_FRED_data(ticker: str, use_cache: bool) -> dict: 

    cache_path = CACHE_DIR / f"FRED{ticker}.json"
    if use_cache: 
        if cache_path.exists():
            with open(cache_path, "r", encoding="utf-8") as f:
                FREDData = json.load(f)
            print(f"loaded {ticker} from cache")
            return FREDData

    FREDData = get_FRED_data(ticker)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(FREDData, f, indent=4)
    print(f"loaded {ticker} off API")

    return FREDData 


# def main():

#     BASE_dir = Path(__file__).resolve().parent
#     temp_cache = BASE_dir / "ADJ.json"

#     if Path(temp_cache).exists():
#         print("did it get here")
#         return
#     else:
#         with open (temp_cache, "w", encoding="utf-8") as f:
#             return_data = pull_stock_prices("NVDA", False)
#             json.dump(return_data, f, indent=4)
#         print("it got there")

# if __name__ == "__main__":
#     main()