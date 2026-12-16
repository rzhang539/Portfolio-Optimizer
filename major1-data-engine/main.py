from pipeline import pull_stock_prices, pydantic_stocks
from database import init_db, insert_FRED_table, insert_stock_table, confirm_stock_inDB
from config import DEFAULT_STOCK_TICKERS, DEFAULT_FRED_SERIES

def main():
    
    stock_list = DEFAULT_STOCK_TICKERS[:]

    #pull stock info off AlphaVantage
    pull_stock_prices(stock_list)

    #filter cached tickers through pydantic
    init_db()
    for ticker in stock_list:
        clean, bad = pydantic_stocks(ticker)
        print(f"ticker: {ticker} - clean: {len(clean)} - bad: {len(bad)}")
        insert_stock_table(ticker, clean)

        reverted = confirm_stock_inDB(ticker)
        print(f"{ticker} has {len(reverted)} entries in DB")




   

if __name__ == "__main__":
    main()