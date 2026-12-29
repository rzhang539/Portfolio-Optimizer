import pytest
from pydantic import ValidationError
from pipeline import stockprices, pydantic_stocks 

def test_stockprices_reject_negative_prices():
    with pytest.raises(ValidationError):
        stockprices("2025-01-01", -1)
    with pytest.raises(ValidationError):
        stockprices("2025-02-02", -10)

def test_stockprices_reject_bad_date():
    with pytest.raises(ValidationError):
        stockprices("2000-20-20", 10)
    with pytest.raises(ValidationError):
        stockprices("19-19-19", 10)

