import requests
import time 
import json 
import datetime as dt
from pathlib import Path 
from pydantic import BaseModel, field_validator, Field
from typing import Annotated

from config import ALPHAVANTAGE_KEY


def get_stock_prices_AV(ticker: str) -> dict:

    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_WEEKLY&symbol={ticker}&apikey={ALPHAVANTAGE_KEY}'
    r = requests.get(url)
    time.sleep(5)
    data = r.json()
    return data['Weekly Time Series']


def pull_stock_prices(ticker: list[str]) -> list[dict]:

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

    return AVdata 