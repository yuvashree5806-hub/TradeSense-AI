WATCHLIST = [
    {"symbol": "AAPL", "name": "Apple Inc.", "sector": "Technology"},
    {"symbol": "MSFT", "name": "Microsoft Corp.", "sector": "Technology"},
    {"symbol": "GOOGL", "name": "Alphabet Inc.", "sector": "Communication"},
    {"symbol": "AMZN", "name": "Amazon.com Inc.", "sector": "Consumer"},
    {"symbol": "NVDA", "name": "NVIDIA Corp.", "sector": "Technology"},
    {"symbol": "TSLA", "name": "Tesla Inc.", "sector": "Automotive"},
    {"symbol": "META", "name": "Meta Platforms", "sector": "Communication"},
    {"symbol": "JPM", "name": "JPMorgan Chase", "sector": "Financials"},
    {"symbol": "V", "name": "Visa Inc.", "sector": "Financials"},
    {"symbol": "UNH", "name": "UnitedHealth Group", "sector": "Healthcare"},
]

INDEXES = [
    {"symbol": "^GSPC", "name": "S&P 500", "key": "sp500"},
    {"symbol": "^IXIC", "name": "Nasdaq Composite", "key": "nasdaq"},
    {"symbol": "^DJI", "name": "Dow Jones", "key": "dow"},
    {"symbol": "^VIX", "name": "CBOE VIX", "key": "vix"},
]

STOCK_LOOKUP = {item["symbol"]: item for item in WATCHLIST}
