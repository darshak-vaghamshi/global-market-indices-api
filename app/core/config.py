from typing import Dict
from dataclasses import dataclass

# API Configuration
CACHE_DURATION = 15  # seconds
MAX_WORKERS = 14
REFRESH_INDICATOR = "Refreshing market data..."

# CORS Settings
CORS_ORIGINS = ["*"]
CORS_CREDENTIALS = True
CORS_METHODS = ["*"]
CORS_HEADERS = ["*"]


@dataclass
class IndexEntry:
    symbol: str
    name: str
    group: str = "Other"


INDEXES: Dict[str, IndexEntry] = {
    # India
    "SENSEX": IndexEntry("^BSESN", "BSE Sensex", "India"),
    "NIFTY50": IndexEntry("^NSEI", "Nifty 50", "India"),
    "NIFTYBANK": IndexEntry("^NSEBANK", "Nifty Bank", "India"),
    "NIFTYIT": IndexEntry("^CNXIT", "Nifty IT", "India"),
    "NIFTYAUTO": IndexEntry("^CNXAUTO", "Nifty Auto", "India"),
    "NIFTYPHARMA": IndexEntry("^CNXPHARMA", "Nifty Pharma", "India"),
    "NIFTYREALTY": IndexEntry("^CNXREALTY", "Nifty Realty", "India"),
    
    # USA
    "DOW": IndexEntry("^DJI", "Dow Jones Industrial Average", "USA"),
    "SPX": IndexEntry("^GSPC", "S&P 500", "USA"),
    "NASDAQ": IndexEntry("^IXIC", "NASDAQ Composite", "USA"),
    "NDX": IndexEntry("^NDX", "NASDAQ-100", "USA"),
    "VIX": IndexEntry("^VIX", "CBOE Volatility Index", "USA"),
    
    # Asia
    "NIKKEI": IndexEntry("^N225", "Nikkei 225", "Asia"),
    "HSI": IndexEntry("^HSI", "Hang Seng", "Asia"),
    "SHANGHAI": IndexEntry("000001.SS", "Shanghai Composite", "Asia"),
    
    # Crypto & Commodities
    "BTC": IndexEntry("BTC-USD", "Bitcoin", "Crypto"),
    "ETH": IndexEntry("ETH-USD", "Ethereum", "Crypto"),
    "GOLD": IndexEntry("GC=F", "Gold (COMEX)", "Commodities"),
    
    # Forex
    "USDINR": IndexEntry("INR=X", "USD/INR", "Forex"),
    
    # Popular Indian Stocks
    "RELIANCE": IndexEntry("RELIANCE.NS", "Reliance Industries", "Indian Stocks"),
    "TCS": IndexEntry("TCS.NS", "Tata Consultancy Services", "Indian Stocks"),
    "HDFCBANK": IndexEntry("HDFCBANK.NS", "HDFC Bank", "Indian Stocks"),
}