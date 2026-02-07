from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class PriceInfo(BaseModel):
    value: Optional[float] = None
    display: str = "N/A"


class ChangeInfo(BaseModel):
    percent: Optional[float] = None
    absolute: Optional[float] = None
    display: str = "N/A"
    direction: Optional[str] = None


class MarketEntry(BaseModel):
    code: str
    symbol: str
    name: str
    group: str
    price: PriceInfo
    change: ChangeInfo
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    volume: Optional[int] = None
    currency: Optional[str] = None
    market_state: Optional[str] = None
    market_time: Optional[str] = None
    retrieved_at: Optional[str] = None
    status: str = "ok"
    error_message: Optional[str] = None


class MarketResponse(BaseModel):
    status: str
    last_refresh: Optional[str]
    refresh_interval_seconds: int
    total_entries: int
    indices: List[MarketEntry]
    server_time: str


class IndexInfo(BaseModel):
    code: str
    symbol: str
    name: str
    group: str


class IndexListResponse(BaseModel):
    count: int
    groups: Dict[str, List[Dict[str, str]]]
    indexes: List[IndexInfo]


class HealthResponse(BaseModel):
    status: str
    last_refresh: Optional[str]
    cache_age_seconds: Optional[int]
    needs_refresh: bool
    refresh_interval_seconds: int
    cached_entries: int
    total_indexes: int