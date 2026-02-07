import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Any, Dict, Optional

import yfinance as yf

from app.core.config import INDEXES, CACHE_DURATION, MAX_WORKERS, REFRESH_INDICATOR


def isoformat_from_timestamp(value: Optional[float]) -> Optional[str]:
    if value is None:
        return None
    return datetime.fromtimestamp(value).isoformat()


class MarketDataManager:
    def __init__(self) -> None:
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.last_refresh: Optional[float] = None
        self._refresh_lock = asyncio.Lock()

    def needs_refresh(self) -> bool:
        if not self.cache or self.last_refresh is None:
            return True
        return (time.time() - self.last_refresh) > CACHE_DURATION

    def _format_price(self, value: Optional[float]) -> Dict[str, Any]:
        return {
            "value": value,
            "display": f"{value:,.2f}" if value is not None else "N/A",
        }

    def _format_change(self, value: Optional[float], absolute: Optional[float] = None) -> Dict[str, Any]:
        if value is None:
            return {
                "percent": None,
                "absolute": absolute,
                "display": "N/A",
                "direction": None
            }
        
        direction = "up" if value > 0 else "down" if value < 0 else "flat"
        return {
            "percent": value,
            "absolute": absolute,
            "display": f"{value:+.2f}%",
            "direction": direction,
        }

    def _blank_entry(self, code: str) -> Dict[str, Any]:
        meta = INDEXES[code]
        return {
            "code": code,
            "symbol": meta.symbol,
            "name": meta.name,
            "group": meta.group,
            "price": self._format_price(None),
            "change": self._format_change(None),
            "open": None,
            "high": None,
            "low": None,
            "volume": None,
            "currency": None,
            "market_state": None,
            "market_time": None,
            "retrieved_at": None,
            "status": "stale",
        }

    def _fetch_single(self, code: str) -> Dict[str, Any]:
        meta = INDEXES[code]
        try:
            ticker = yf.Ticker(meta.symbol)
            hist = ticker.history(period="1d", interval="1m")
            
            price_value = None
            change_percent = None
            change_absolute = None
            open_price = None
            high_price = None
            low_price = None
            volume = None
            
            if not hist.empty:
                latest = hist.iloc[-1]
                price_value = float(latest['Close']) if 'Close' in latest and latest['Close'] is not None else None
                open_price = float(latest['Open']) if 'Open' in latest and latest['Open'] is not None else None
                high_price = float(latest['High']) if 'High' in latest and latest['High'] is not None else None
                low_price = float(latest['Low']) if 'Low' in latest and latest['Low'] is not None else None
                volume = int(latest['Volume']) if 'Volume' in latest and latest['Volume'] is not None else None
                
                if price_value is not None and open_price is not None and open_price != 0:
                    change_absolute = price_value - open_price
                    change_percent = (change_absolute / open_price) * 100
            
            info = {}
            if price_value is None:
                try:
                    fast_info = ticker.fast_info
                    if hasattr(fast_info, 'last_price') and fast_info.last_price:
                        price_value = float(fast_info.last_price)
                    elif hasattr(fast_info, 'regularMarketPrice') and fast_info.regularMarketPrice:
                        price_value = float(fast_info.regularMarketPrice)
                except:
                    pass
                
                info = ticker.info or {}
                
                if price_value is None:
                    price_candidates = (
                        info.get("regularMarketPrice"),
                        info.get("currentPrice"),
                        info.get("ask"),
                        info.get("bid"),
                        info.get("regularMarketPreviousClose"),
                        info.get("previousClose"),
                    )
                    for candidate in price_candidates:
                        if candidate is not None:
                            try:
                                price_value = float(candidate)
                                break
                            except (TypeError, ValueError):
                                continue
                
                if change_percent is None:
                    change_raw = info.get("regularMarketChangePercent")
                    if change_raw is not None:
                        try:
                            change_percent = float(change_raw)
                            if abs(change_percent) < 1:
                                change_percent *= 100
                        except (TypeError, ValueError):
                            pass
                
                if change_absolute is None:
                    change_abs_raw = info.get("regularMarketChange")
                    if change_abs_raw is not None:
                        try:
                            change_absolute = float(change_abs_raw)
                        except (TypeError, ValueError):
                            pass
                
                if open_price is None:
                    open_price = info.get("regularMarketOpen") or info.get("open")
                if high_price is None:
                    high_price = info.get("dayHigh") or info.get("regularMarketDayHigh")
                if low_price is None:
                    low_price = info.get("dayLow") or info.get("regularMarketDayLow")
                if volume is None:
                    volume = info.get("volume") or info.get("regularMarketVolume")
            else:
                info = ticker.info or {}

            market_time_raw = info.get("regularMarketTime")
            market_time_iso = (
                isoformat_from_timestamp(float(market_time_raw))
                if isinstance(market_time_raw, (int, float))
                else None
            )

            return {
                "code": code,
                "symbol": meta.symbol,
                "name": meta.name,
                "group": meta.group,
                "price": self._format_price(price_value),
                "change": self._format_change(change_percent, change_absolute),
                "open": open_price,
                "high": high_price,
                "low": low_price,
                "volume": volume,
                "currency": info.get("currency"),
                "market_state": info.get("marketState"),
                "market_time": market_time_iso,
                "retrieved_at": isoformat_from_timestamp(time.time()),
                "status": "ok",
            }
        except Exception as exc:
            entry = self._blank_entry(code)
            entry.update({"status": "error", "error_message": str(exc)})
            return entry

    def _fetch_all(self) -> Dict[str, Dict[str, Any]]:
        results: Dict[str, Dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            future_to_code = {
                executor.submit(self._fetch_single, code): code for code in INDEXES
            }
            for future in as_completed(future_to_code):
                code = future_to_code[future]
                try:
                    results[code] = future.result()
                except Exception as exc:
                    entry = self._blank_entry(code)
                    entry.update({"status": "error", "error_message": str(exc)})
                    results[code] = entry
        return results

    async def refresh(self, force: bool = False) -> None:
        async with self._refresh_lock:
            if not force and not self.needs_refresh():
                return

            print(REFRESH_INDICATOR)
            start_time = time.time()
            new_cache = await asyncio.to_thread(self._fetch_all)
            self.cache = new_cache
            self.last_refresh = time.time()
            elapsed = time.time() - start_time
            print(f"Market data refreshed in {elapsed:.2f}s at {datetime.now().strftime('%H:%M:%S')}")

    def get_data(self) -> Dict[str, Any]:
        indices = [
            self.cache.get(code, self._blank_entry(code))
            for code in INDEXES
        ]

        return {
            "status": "success",
            "last_refresh": isoformat_from_timestamp(self.last_refresh),
            "refresh_interval_seconds": CACHE_DURATION,
            "total_entries": len(indices),
            "indices": indices,
            "server_time": datetime.now().isoformat(),
        }


# Create global instance
market_data = MarketDataManager()
