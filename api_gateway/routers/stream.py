"""WebSocket endpoint for live analysis streaming via Redis Pub/Sub."""

import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from api_gateway.config import settings

router = APIRouter(tags=["stream"])


@router.websocket("/ws/jobs/{job_id}/live")
async def live_stream(websocket: WebSocket, job_id: str) -> None:
    await websocket.accept()
    import redis.asyncio as aioredis

    r = aioredis.from_url(settings.redis_url)
    pubsub = r.pubsub()
    await pubsub.subscribe(f"job:{job_id}:stream")

    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                data = message["data"]
                if isinstance(data, bytes):
                    data = data.decode()
                await websocket.send_text(data)
                parsed = json.loads(data)
                if parsed.get("type") == "job_complete":
                    break
    except WebSocketDisconnect:
        pass
    finally:
        await pubsub.unsubscribe(f"job:{job_id}:stream")
        await r.aclose()
