"""Mock Live Schedule API tool with 2.0 s timeout, cache, and stale-cache fallback."""

import time
from typing import Dict, Optional


LIVE_SCHEDULE_DATA: Dict[str, dict] = {
    "hall 1": {
        "hall": "Hall 1",
        "gate": "Gate 2",
        "open_time": "09:30 AM - 06:30 PM",
        "next_session": "11:00 AM: Smart Packaging Keynote (Main Stage)",
        "status": "Open",
    },
    "hall 2": {
        "hall": "Hall 2",
        "gate": "Gate 3",
        "open_time": "09:30 AM - 06:30 PM",
        "next_session": "02:00 PM: Industrial Robotics Demo",
        "status": "Open",
    },
    "hall 4": {
        "hall": "Hall 4",
        "gate": "Gate 4",
        "open_time": "10:00 AM - 06:30 PM",
        "next_session": "03:30 PM: Clean Energy & Solar Panel",
        "status": "Open (Power check completed)",
    },
    "hall 5": {
        "hall": "Hall 5",
        "gate": "Gate 7 (Heavy Machinery)",
        "open_time": "09:00 AM - 07:00 PM",
        "next_session": "04:00 PM: CNC Automation Live",
        "status": "Open",
    },
}


class LiveScheduleAPI:
    """Simulates a live REST schedule endpoint with timeout, TTL cache, and fallback."""

    def __init__(self, timeout_s: float = 2.0, cache_ttl_s: float = 300.0):
        self.timeout_s = timeout_s
        self.cache_ttl_s = cache_ttl_s
        self._cache: Dict[str, tuple[float, dict]] = {}
        self.simulate_outage = False
        self.simulated_delay_s = 0.0

    def fetch_hall_schedule(self, query: str) -> dict:
        q = query.lower()
        target_key = "hall 1"
        for key in LIVE_SCHEDULE_DATA:
            if key in q:
                target_key = key
                break

        now = time.time()
        cached = self._cache.get(target_key)
        if cached and (now - cached[0]) < self.cache_ttl_s and not self.simulate_outage:
            return {"source": "cache", "stale": False, "data": cached[1]}

        if self.simulated_delay_s > self.timeout_s or self.simulate_outage:
            if cached:
                return {"source": "stale_cache_fallback", "stale": True, "data": cached[1]}
            raise TimeoutError(f"Live Schedule API timed out after {self.timeout_s:.1f} s.")

        data = LIVE_SCHEDULE_DATA[target_key]
        self._cache[target_key] = (now, data)
        return {"source": "live_api", "stale": False, "data": data}
