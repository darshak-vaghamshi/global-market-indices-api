import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import asyncio
import contextlib
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import (
    CORS_ORIGINS,
    CORS_CREDENTIALS,
    CORS_METHODS,
    CORS_HEADERS,
    CACHE_DURATION,
)
from app.core.market_data import market_data, isoformat_from_timestamp
from app.api.routers import markets


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Performing initial market data fetch...")
    await market_data.refresh(force=True)

    async def auto_refresh() -> None:
        try:
            while True:
                await asyncio.sleep(5)
                if market_data.needs_refresh():
                    await market_data.refresh()
        except asyncio.CancelledError:
            return

    task = asyncio.create_task(auto_refresh())
    try:
        yield
    finally:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task


app = FastAPI(
    title="Global Market Indices API",
    description="Live market data with real-time updates from Yahoo Finance",
    version="2.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=CORS_CREDENTIALS,
    allow_methods=CORS_METHODS,
    allow_headers=CORS_HEADERS,
)

app.include_router(markets.router)


@app.get("/")
async def root():
    return {
        "message": "Global Market Indices API - Real-Time Market Data",
        "version": "2.2.0",
        "docs": "/docs",
        "endpoints": {
            "GET /api/markets": "All markets (use ?force_refresh=true to force update)",
            "GET /api/markets/{code}": "Single market by code",
            "POST /api/markets/refresh": "Force immediate refresh",
            "GET /api/indexes": "List all available market codes",
            "GET /api/health": "Health check and cache status",
        },
        "features": [
            "Real-time data updates every 15 seconds",
            "Intraday 1-minute history for accurate prices",
            "OHLCV data (Open, High, Low, Close, Volume)",
            "Change percentage and absolute values",
            "Multi-threaded parallel fetching",
            "CORS enabled for browser access",
        ],
        "last_refresh": isoformat_from_timestamp(market_data.last_refresh),
        "refresh_interval_seconds": CACHE_DURATION,
        "server_time": datetime.now().isoformat(),
    }


if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print("Starting Global Market API Server v2.2.0")
    print("=" * 60)
    print("Features:")
    print("  ✓ Real-time updates every 15 seconds")
    print("  ✓ Intraday 1-minute data for accuracy")
    print("  ✓ OHLCV data included")
    print("  ✓ Parallel fetching with 14 workers")
    print("=" * 60)
    print("Open http://127.0.0.1:8000/docs for API documentation")
    print("=" * 60)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")