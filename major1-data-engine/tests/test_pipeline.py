import pytest
import sqlite3
from pydantic import ValidationError
from pipeline import stockprices, pydantic_stocks
from database import insert_stock_table 

def test_stockprices_reject_negative_prices():
    with pytest.raises(ValidationError):
        stockprices(date="2025-01-01", price=-1)
    with pytest.raises(ValidationError):
        stockprices(date="2025-02-02", price=-10)

def test_stockprices_reject_bad_date():
    with pytest.raises(ValidationError):
        stockprices(date="2000-20-20", price=10)
    with pytest.raises(ValidationError):
        stockprices(date="19-19-19", price=10)

def test_stockprices():
    stock1 = stockprices(date="2020-01-01", price=10)
    assert stock1.date == "2020-01-01"
    assert stock1.price == 10

def test_pydantic_stocks_good_rows():
    test1 = {
    "2026-12-24": {
        "1. open": "332.0350",
        "2. high": "334.1050",
        "3. low": "326.6100",
        "4. close": "332.4400",
        "5. adjusted close": "332.4400",
        "6. volume": "21875196",
        "7. dividend amount": "0.0000"
    },
    "2026-12-18": {
        "1. open": "338.5400",
        "2. high": "341.3200",
        "3. low": "330.9400",
        "4. close": "333.9900",
        "5. adjusted close": "333.9900",
        "6. volume": "38974961",
        "7. dividend amount": "0.0000"
    }}

    good, bad = pydantic_stocks("tic1", test1)
    assert good == [("tic1", "2026-12-24", 332.4400), 
                    ("tic1", "2026-12-18", 333.9900)]
    assert bad == []

def test_pydantic_stocks_bad_rows():
    test2 = {
    "2026-12-24": {
        "1. open": "332.0350",
        "2. high": "334.1050",
        "3. low": "326.6100",
        "4. close": "332.4400",
        "5. adjusted close": "332.4400",
        "6. volume": "21875196",
        "7. dividend amount": "0.0000"
    },
    "2026-13-18": {
        "1. open": "338.5400",
        "2. high": "341.3200",
        "3. low": "330.9400",
        "4. close": "333.9900",
        "5. adjusted close": "333.9900",
        "6. volume": "38974961",
        "7. dividend amount": "0.0000"
    }}

    with pytest.raises(ValueError, match="ratio of bad_data is greater than 5%"):
        pydantic_stocks("tic2", test2)

def test_inserting_twice_DB():
    test = [("tic1", "2020-01-01", 30), ("tic1", "2020-01-01", 35)]
    
    conn = sqlite3.connect(":memory:")
    conn.executemany("""
        
    """)
    