import time
import yfinance as yf

def get_live_market_data(ticker: str):
    """Live Market Feeds API (yfinance)"""
    print(f"Fetching live market data for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1d")
        if not hist.empty:
            current_price = hist["Close"].iloc[-1]
            volume = hist["Volume"].iloc[-1]
        else:
            current_price = stock.info.get("currentPrice", 0)
            volume = stock.info.get("volume", 0)
            
        return {
            "ticker": ticker,
            "current_price": current_price,
            "volume": volume,
            "timestamp": time.time()
        }
    except Exception as e:
        print(f"Error fetching market data: {e}")
        return {"ticker": ticker, "current_price": 0, "volume": 0, "timestamp": time.time()}

def get_news_data(ticker: str):
    """News Aggregator (yfinance news)"""
    print(f"Fetching news for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        news_items = stock.news[:3]
        return [{"headline": item.get("title", ""), "source": item.get("publisher", "")} for item in news_items]
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []

def get_fundamental_data(ticker: str):
    """Fundamental Data (yfinance info)"""
    print(f"Fetching fundamental data for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "pe_ratio": info.get("trailingPE", "N/A"),
            "market_cap": info.get("marketCap", "N/A"),
            "debt_to_equity": info.get("debtToEquity", "N/A"),
            "profit_margin": info.get("profitMargins", "N/A")
        }
    except Exception as e:
        print(f"Error fetching fundamentals: {e}")
        return {}

def get_alternative_data(ticker: str):
    """Alternative Data (Mocked for now as real sentiment APIs cost money)"""
    return {
        "twitter_sentiment": 0.65,
        "retail_buying_pressure": "medium"
    }
