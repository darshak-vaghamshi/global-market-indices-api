from typing import Dict, Any
from fastapi import APIRouter, HTTPException

from app.core.config import INDEXES
from app.core.market_data import market_data

router = APIRouter(prefix="/api", tags=["markets"])


@router.get("/markets")
async def get_all_markets(force_refresh: bool = False) -> Dict[str, Any]:
    if force_refresh or market_data.needs_refresh():
        await market_data.refresh(force=force_refresh)
    return market_data.get_data()


@router.post("/markets/refresh")
async def force_refresh() -> Dict[str, Any]:
    await market_data.refresh(force=True)
    payload = market_data.get_data()
    payload.update({"status": "refreshed"})
    return payload


@router.get("/markets/{code}")
async def get_single_market(code: str, force_refresh: bool = False) -> Dict[str, Any]:
    code = code.upper()
    if code not in INDEXES:
        raise HTTPException(status_code=404, detail=f"Market '{code}' not found")

    if force_refresh or market_data.needs_refresh():
        await market_data.refresh(force=force_refresh)

    entry = market_data.cache.get(code)
    if entry is None:
        entry = market_data._blank_entry(code)
        entry["status"] = "stale"
    return entry


@router.get("/indexes")
async def list_indexes() -> Dict[str, Any]:
    grouped = {}
    for code, entry in INDEXES.items():
        if entry.group not in grouped:
            grouped[entry.group] = []
        grouped[entry.group].append({
            "code": code,
            "symbol": entry.symbol,
            "name": entry.name,
        })
    
    return {
        "count": len(INDEXES),
        "groups": grouped,
        "indexes": [
            {
                "code": code,
                "symbol": entry.symbol,
                "name": entry.name,
                "group": entry.group,
            }
            for code, entry in INDEXES.items()
        ],
    }


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    import time
    from app.core.market_data import isoformat_from_timestamp
    
    cache_age = int(time.time() - market_data.last_refresh) if market_data.last_refresh else None
    
    return {
        "status": "healthy",
        "last_refresh": isoformat_from_timestamp(market_data.last_refresh),
        "cache_age_seconds": cache_age,
        "needs_refresh": market_data.needs_refresh(),
        "refresh_interval_seconds": CACHE_DURATION,
        "cached_entries": len(market_data.cache),
        "total_indexes": len(INDEXES),
    }