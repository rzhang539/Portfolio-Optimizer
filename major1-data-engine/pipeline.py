from pathlib import Path 
import json
from pydantic import ValidationError, field_validator, Field, BaseModel 
import datetime as dt 
from typing import Annotated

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
        

def pydantic_stocks(loaded_data: list[dict]) -> tuple[list[str], list[str]]:

        cleaned_data = []
        bad_data = [] 

        for date, price in loaded_data.items():
            try:
                cleaned = stockprices(date=date, price=price["4. close"])   
                cleaned_data.append((cleaned.date, cleaned.price))
            except ValidationError as exe:
                bad_data.append((date, price))
                print(exe)

        return cleaned_data, bad_data
