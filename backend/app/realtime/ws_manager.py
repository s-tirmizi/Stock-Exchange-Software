"""
WebSocket broadcast manager -- MASTER PROMPT #7/#38.

The browser never polls PSX directly. This manager fans out ticker/quote
updates pulled from the active provider (ingested on an interval by
`realtime_loop`) to connected WebSocket clients. In DEMO mode the "ingestion"
is just periodic calls to DemoProvider (still clearly tagged DataStatus.DEMO
end-to-end); in realtime mode it would instead be fed by the ingestion
service sitting on the authorized PSX feed (see providers/psx_realtime.py).
"""

from __future__ import annotations

import asyncio
import json
import logging

from fastapi import WebSocket

from app.api.serializers import to_jsonable
from app.providers.psx_realtime import FeedNotConfiguredError, FeedUnavailableError
from app.services.provider_factory import get_provider_bundle

logger = logging.getLogger("psx_nova.ws")


class ConnectionManager:
    def __init__(self):
        self.active: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, ws: WebSocket):
        await ws.accept()
        async with self._lock:
            self.active.add(ws)

    async def disconnect(self, ws: WebSocket):
        async with self._lock:
            self.active.discard(ws)

    async def broadcast(self, message: dict):
        payload = json.dumps(message)
        dead = []
        for ws in list(self.active):
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(ws)


manager = ConnectionManager()


async def realtime_loop(interval_seconds: float = 3.0):
    """Background task: pulls quotes from the active provider and
    broadcasts them. On feed failure, broadcasts a LIVE FEED UNAVAILABLE
    event instead of fabricating a tick (MASTER PROMPT #50)."""
    while True:
        bundle = get_provider_bundle()
        provider = bundle.realtime
        try:
            universe = provider.get_bank_universe()
            quotes = provider.get_quotes([c.symbol for c in universe])
            await manager.broadcast({
                "type": "ticker_update",
                "data_status": bundle.mode.upper() if bundle.demo_fallback else "LIVE",
                "quotes": to_jsonable(quotes),
            })
        except (FeedNotConfiguredError, FeedUnavailableError) as exc:
            logger.warning("Realtime feed unavailable: %s", exc)
            await manager.broadcast({
                "type": "feed_unavailable",
                "message": "LIVE FEED UNAVAILABLE",
                "detail": str(exc),
            })
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("Unexpected error in realtime loop")
            await manager.broadcast({"type": "feed_unavailable", "message": "LIVE FEED UNAVAILABLE", "detail": str(exc)})
        await asyncio.sleep(interval_seconds)
