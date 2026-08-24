"""
Selects the active MarketDataProvider from environment configuration.

MASTER PROMPT #49: "Never silently substitute demo data for production
data." This factory makes the choice explicit and logs it loudly at
startup. DemoProvider is only ever chosen when DATA_MODE=demo, or when
DATA_MODE=realtime/historical but the corresponding provider reports
is_configured() == False -- in which case a warning is logged AND the
`active_provider_is_demo` flag the API exposes (see /api/system/status)
is set to True, so the frontend can render the DEMO DATA banner instead
of pretending it's connected to a real feed.
"""

from __future__ import annotations

import logging
import os
from functools import lru_cache

from app.providers.demo import DemoProvider
from app.providers.psx_historical import PSXHistoricalProvider
from app.providers.psx_realtime import PSXRealtimeProvider

logger = logging.getLogger("psx_nova.provider_factory")


class ProviderBundle:
    def __init__(self, realtime, historical, mode: str, demo_fallback: bool):
        self.realtime = realtime
        self.historical = historical
        self.mode = mode
        self.demo_fallback = demo_fallback


@lru_cache
def get_provider_bundle() -> ProviderBundle:
    data_mode = os.getenv("DATA_MODE", "demo").lower()  # demo | realtime | historical

    if data_mode == "demo":
        demo = DemoProvider()
        logger.warning("PSX NOVA starting in DEMO mode. All data is synthetic (DataStatus.DEMO).")
        return ProviderBundle(realtime=demo, historical=demo, mode="demo", demo_fallback=True)

    realtime = PSXRealtimeProvider()
    historical = PSXHistoricalProvider()

    if data_mode == "realtime" and not realtime.is_configured():
        logger.warning(
            "DATA_MODE=realtime but PSX_FEED_HOST/PSX_FEED_API_KEY are not "
            "set. Falling back to DemoProvider for realtime data; the API "
            "will report DataStatus.DEMO, never LIVE."
        )
        demo = DemoProvider()
        return ProviderBundle(realtime=demo, historical=historical if historical.is_configured() else demo,
                               mode="demo", demo_fallback=True)

    if data_mode == "historical" and not historical.is_configured():
        logger.warning(
            "DATA_MODE=historical but PSX_EOD_DATA_PATH is not set. "
            "Falling back to DemoProvider."
        )
        demo = DemoProvider()
        return ProviderBundle(realtime=demo, historical=demo, mode="demo", demo_fallback=True)

    logger.info("PSX NOVA starting in %s mode against authorized provider(s).", data_mode)
    return ProviderBundle(realtime=realtime, historical=historical, mode=data_mode, demo_fallback=False)
