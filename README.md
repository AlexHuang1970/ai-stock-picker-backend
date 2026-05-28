# Backend for AI Stock Picker

This is a FastAPI service that provides stock picking based on user input (risk preference, investment goal, market cap min, dividend yield min).

## Endpoints

- `GET /health` - returns {"status": "ok"}
- `POST /pick` - returns a list of up to 10 stock results.

### Request Body for /pick
```json
{
  "risk": "conservative|moderate|aggressive",
  "goal": "short_term|long_term|dividend",
  "market_cap_min": 0.0, // in billions of currency (e.g., USD)
  "dividend_yield_min": 0.0 // in percentage
}
```

### Response
Array of objects:
```json
[
  {
    "symbol": "2330.TW",
    "name": "Taiwan Semiconductor Manufacturing Company",
    "pe_ratio": 18.5,
    "roe": 0.22,
    "market_cap": 1200000000000,
    "dividend_yield": 0.045,
    "current_price": 580.0
  }
]
```

## Running Locally

1. Create a virtual environment: `python3 -m venv venv`
2. Activate it: `source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Run the server: `uvicorn main:app --host 0.0.0.0 --port 8000`

## Deployment

### Using Docker
```bash
docker build -t stock-picker-api .
docker run -p 8000:8000 stock-picker-api
```

### Deploy to Render.com (free tier)
1. Push this repository to GitHub.
2. In Render, create a new Web Service.
3. Connect your GitHub repository.
4. Set the build command to: `pip install -r requirements.txt`
5. Set the start command to: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Render will automatically provide a PORT environment variable.

### Deploy to Railway.app
Similar to Render, but Railway automatically detects the Dockerfile or uses the start command from a `railway.json`.

## Notes
- The API uses yfinance to fetch stock data. It caches results for 10 minutes to avoid excessive requests.
- The universe of stocks is currently hardcoded to a few examples. In production, you might want to load a larger list from a file or database.