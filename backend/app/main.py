from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as api_router
from app.realtime.ws_manager import manager, realtime_loop

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("psx_nova")

_bg_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _bg_task
    _bg_task = asyncio.create_task(realtime_loop())
    logger.info("PSX NOVA backend started.")
    yield
    if _bg_task:
        _bg_task.cancel()


app = FastAPI(
    title="PSX NOVA -- Commercial Banks Intelligence API",
    description="Real-time Pakistan Commercial Banks intelligence backend. "
                 "See DATA_MODE in .env for demo/realtime/historical provider selection.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "psx-nova-backend"}


@app.websocket("/ws/ticker")
async def ws_ticker(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # client doesn't need to send anything; keep the socket alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
