from pydantic import ValidationError, field_validator, Field, BaseModel 
import datetime as dt 
from typing import Annotated

class stockprices(BaseModel):
    date: str
    price: Annotated[float, Field(gt=0)] 

    @field_validator('date', mode='after')
    @classmethod
    def filter_date(cls, date):
        return dt.date.fromisoformat(date).isoformat()
        

def pydantic_stocks(ticker: str, loaded_data: dict) -> tuple[list[tuple[str, str, float]], list[tuple]]:

    cleaned_data = []
    bad_data = [] 

    for date, price in loaded_data.items():
        try:
            cleaned = stockprices(date=date, price=price["4. close"])   
            cleaned_data.append((ticker, cleaned.date, cleaned.price))
        except ValidationError as exe:
            bad_data.append((ticker, date, price))
            print(exe)

    len_good = len(cleaned_data)
    len_bad = len(bad_data)
    len_total = len_good + len_bad 

    if ((len_bad/len_total) > 0.05):
        raise ValueError("ratio of bad_data is greater than 5%")

    print(f"    {ticker} has good: {len_good}, bad: {len_bad}, %ofbad {(len_bad/len_total):.3f}")
    return cleaned_data, bad_data

class FREDdata(BaseModel):
    date: str
    value: float

    @field_validator('date', mode='after')
    @classmethod
    def date_clean(cls, date):
        return dt.date.fromisoformat(date).isoformat()

    @field_validator('value', mode='before')
    @classmethod
    def value_clean(cls, value):
        if value in ['None', 'none','']:
            raise ValueError(f"missing value: {value!r}")
        else:
            return value 
        
def pydantic_FRED(ticker: str, data: dict) -> tuple[list[str, str, float], list[str, float]]:

    good_data = []
    bad_data = []
    delibrate_skip = 0

    for individual in data: 
        if (individual['value'] == '.'):
            delibrate_skip += 1
            continue 
        try:
            cleaned = FREDdata(date=individual["date"], value=individual["value"])
            good_data.append((ticker, cleaned.date, cleaned.value))
        except ValidationError as exe:
            # print(exe)
            bad_data.append(individual)

    len_good = len(good_data)
    len_bad = len(bad_data)
    len_total = len_good + len_bad

    if ((len_bad / len_total) > 0.05):
        raise ValueError(f"{ticker} ratio of bad_data is greater than 5%")

    print(f"    {ticker} has good: {len_good}, bad: {len_bad} % ofbad: {(len_bad/len_total):.3f} and delibrate_skip: {delibrate_skip}")
    return good_data, bad_data
