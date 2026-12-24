import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "portfolio.db"
CACHE_DIR = DATA_DIR / "cache"

# API keys & external settings
ALPHAVANTAGE_KEY = os.getenv("ALPHAVANTAGE_KEY", "").strip()
ALPHAVANTAGE_KEY_OLD = os.getenv("ALPHAVANTAGE_KEY_OLD", "").strip()
FRED_API_KEY = os.getenv("FRED_API_KEY", "").strip()
EDGAR_IDENTITY = os.getenv("AGENT_HEADER", "PortfolioOptimizer user@example.com").strip()

# Default data window & starter multi-asset ETF universe
DEFAULT_START_DATE = os.getenv("PORTFOLIO_START_DATE", "1998-01-01")
DEFAULT_STOCK_TICKERS = [
    "SPY", "QQQ", "IWM",
    "AAPL", "MSFT", "META", "NVDA", "TSM",
    "ABBV", "BMY", "COST", "TGT", "WMT", "BRK-B",
    "EWZ", "EWY", "EWT", "EWJ", "KWEB",
    "GLD", "GDX", "SLV", "USO"
]
DEFAULT_FRED_SERIES = [
    "DGS10",     # 10-Year Treasury Yield
    "DGS2",      # 2-Year Treasury Yield
    "FEDFUNDS",  # Federal Funds Effective Rate
    "CPIAUCSL",  # Consumer Price Index (CPI)
    "UNRATE",    # Unemployment Rate
    "VIXCLS",    # CBOE Volatility Index (VIX)
]

def ensure_dirs() -> None:
    """Create data and cache directories if they do not exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)