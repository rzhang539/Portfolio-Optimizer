import pytest
import sqlite3
from pathlib import Path

from pydantic import ValidationError
from pipeline import stockprices, pydantic_stocks, FREDdata, pydantic_FRED
from database import init_db, insert_stock_table, insert_FRED_table, confirm_FRED_inDB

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


def test_upsert_stockDB(tmp_path):
    test1 = [("tic1", "2020-01-01", 30), ("tic1", "2020-01-01", 35)]

    temp_DB = tmp_path / "temp.DB"
    init_db(temp_DB)
    insert_stock_table(temp_DB, test1)

    with sqlite3.connect(temp_DB) as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT *
            FROM stocks
        """)
        returned_data = cur.fetchall()
        assert len(returned_data) == 1
        assert returned_data == [("2020-01-01", "tic1", 35)]
        cur.close()

def test_insertingtwice_stockDB(tmp_path):
    input1 = [("tick1", "2020-01-01", 30)]
    input2 = [("tick1", "2020-01-01", 40)]
    temp_DB = tmp_path / "temp.DB"

    init_db(temp_DB)
    insert_stock_table(temp_DB, input1)
    insert_stock_table(temp_DB, input2)

    with sqlite3.connect(temp_DB) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM stocks
        """)
        returned_data = cursor.fetchall()
    conn.close()

    assert len(returned_data) == 1
    assert returned_data == [("2020-01-01", "tick1", 40)]

def test_FREDdata_good_entry():
    testFRED1 = FREDdata(date="2020-01-01", value=3.5)
    assert testFRED1.date == "2020-01-01"
    assert testFRED1.value == 3.5 

def test_FREDdata_bad_entry():
    with pytest.raises(ValueError):
        FREDdata(date="2020-01-01", value="")

def test_pydantic_FRED_good_entry():
    test_data = [
    {
        "realtime_start": "2026-12-01",
        "realtime_end": "2026-12-01",
        "date": "1954-07-01",
        "value": "."
    },
    {
        "realtime_start": "2026-12-01",
        "realtime_end": "2026-12-01",
        "date": "1954-08-01",
        "value": "1.22"
    },
    {
        "realtime_start": "2026-12-01",
        "realtime_end": "2026-12-01",
        "date": "1954-09-01",
        "value": "1.07"
    }]

    good_data, bad_data = pydantic_FRED("AAA", test_data)
    assert len(good_data) == 2
    assert good_data == [('AAA', '1954-08-01', 1.22), ('AAA', '1954-09-01', 1.07)]

    test_data2 = [
    {
        "realtime_start": "2026-12-01",
        "realtime_end": "2026-12-01",
        "date": "1954-07-01",
        "value": "."
    },
    {
        "realtime_start": "2026-12-01",
        "realtime_end": "2026-12-01",
        "date": "1954-08008-01",
        "value": "1.22"
    }]    

    with pytest.raises(ValueError, match="ratio of bad_data is greater than 5%"):
        pydantic_FRED("AAA", test_data2)

def test_DB_upsert(tmp_path):
    temp_DB = tmp_path / "test.db"

    test_data = [("AAA", "2020-01-01", 1.5), ("AAA", "2020-01-01", 1.8), ("AAA", "2020-01-01", 10.5)]

    init_db(temp_DB)
    insert_FRED_table(temp_DB, test_data)

    with sqlite3.connect(temp_DB) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM fred
        """)
        returned_data = cursor.fetchall()
    conn.close() 

    assert len(returned_data) == 1
    assert returned_data == [("2020-01-01", "AAA", 10.5)]

def test_DB_inserts(tmp_path):
    temp_DB = tmp_path / "test.db"
    init_db(temp_DB)
    test1 = [('AAA', '2020-10-10', 1.5)]
    test2 = [('BBB', '2022-01-01', 2.5)]
    insert_FRED_table(temp_DB, test1)
    insert_FRED_table(temp_DB, test2)

    with sqlite3.connect(temp_DB) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM fred
        """)
        returned_data = cursor.fetchall()
    conn.close()

    assert len(returned_data) == 2
    assert returned_data == [('2020-10-10', "AAA", 1.5), ("2022-01-01", "BBB", 2.5)]

def test_DB_bad_entries(tmp_path):
    temp_DB = tmp_path / "test.db"
    init_db(temp_DB)
    test1 = [('2020-10-10', 1.5)]

    with pytest.raises(sqlite3.ProgrammingError):
        insert_FRED_table(temp_DB, test1)