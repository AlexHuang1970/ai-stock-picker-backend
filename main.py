from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import yfinance as yf
import pandas as pd
import time
from cachetools import TTLCache

app = FastAPI(title="AI Stock Picker API")

# Cache for stock info with TTL of 10 minutes (600 seconds)
stock_cache = TTLCache(maxsize=500, ttl=600)

class UserInput(BaseModel):
    risk: str  # conservative, moderate, aggressive
    goal: str  # short_term, long_term, dividend
    market_cap_min: float = 0.0  # in billions, optional
    dividend_yield_min: float = 0.0  # percentage, optional

class StockResult(BaseModel):
    symbol: str
    name: str
    pe_ratio: Optional[float] = None
    roe: Optional[float] = None
    market_cap: Optional[float] = None
    dividend_yield: Optional[float] = None
    current_price: Optional[float] = None

def fetch_stock_data(symbols: List[str]) -> Dict[str, Dict[str, Any]]:
    data = {}
    for sym in symbols:
        cached = stock_cache.get(sym)
        if cached is not None:
            data[sym] = cached
            continue
        try:
            ticker = yf.Ticker(sym)
            info = ticker.info
            # Extract needed fields
            info_extracted = {
                "name": info.get("shortName", sym),
                "pe_ratio": info.get("trailingPE"),
                "roe": info.get("returnOnEquity"),
                "market_cap": info.get("marketCap"),
                "dividend_yield": info.get("dividendYield"),
                "current_price": info.get("regularMarketPrice"),
            }
            stock_cache[sym] = info_extracted
            data[sym] = info_extracted
        except Exception:
            data[sym] = {}
    return data

def simple_filter(user_input: UserInput, candidates: List[str]) -> List[StockResult]:
    data = fetch_stock_data(candidates)
    results = []
    for sym, info in data.items():
        if not info:
            continue
        pe = info.get("pe_ratio")
        roe = info.get("roe")
        market_cap = info.get("market_cap")
        div_yield = info.get("dividend_yield")
        price = info.get("current_price")
        # Simple rule based on risk/goal
        if user_input.risk == "conservative":
            if pe is None or pe > 20:
                continue
            if roe is None or roe < 0.05:
                continue
        elif user_input.risk == "moderate":
            if pe is None or pe > 30:
                continue
            if roe is None or roe < 0.03:
                continue
        else:  # aggressive
            # less strict
            pass
        if user_input.goal == "dividend":
            if div_yield is None or div_yield < user_input.dividend_yield_min / 100:
                continue
        # market cap filter
        if market_cap is not None and market_cap < user_input.market_cap_min * 1e9:
            continue
        results.append(
            StockResult(
                symbol=sym,
                name=info.get("name", sym),
                pe_ratio=pe,
                roe=roe,
                market_cap=market_cap,
                dividend_yield=div_yield,
                current_price=price,
            )
        )
    # sort by PE ascending (lower PE first) as a simple ranking
    results.sort(key=lambda x: x.pe_ratio if x.pe_ratio is not None else float('inf'))
    return results[:10]

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/pick", response_model=List[StockResult])
def pick_stocks(user_input: UserInput):
    # For demo, use a fixed list of Taiwan stocks (twse) and US stocks
    # In practice, you could load from a universe CSV
    universe = ["2330.TW", "2317.TW", "2454.TW", "AAPL", "MSFT", "GOOGL"]
    try:
        return simple_filter(user_input, universe)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))