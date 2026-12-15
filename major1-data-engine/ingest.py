import requests
import time 
import json 
import datetime as dt
from pydantic import BaseModel, field_validator, Field
from typing import Annotated

from config import ALPHAVANTAGE_KEY


def get_stock_prices_AV(ticker: str) -> dict:

    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_WEEKLY&symbol={ticker}&apikey={ALPHAVANTAGE_KEY}'
    r = requests.get(url)
    time.sleep(10)
    data = r.json()
    print(data.keys())
    return data['Weekly Time Series']

class stockprices(BaseModel):
    date: str
    price: Annotated[float, Field(gt=0)] 

    @field_validator('date', mode='after')
    @classmethod
    def filter_date(cls, date):
        try:
            return dt.date.fromisoformat(date).isoformat()
        except ValueError as exe:
            raise ValueError(exe)
        


