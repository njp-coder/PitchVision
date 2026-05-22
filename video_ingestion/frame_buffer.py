import asyncio
from collections.abc import AsyncIterator

from video_ingestion.metadata import FramePacket


class FrameBuffer:
    """Async queue wrapper for FramePacket objects."""

    def __init__(self, maxsize: int = 32) -> None:
        self._queue: asyncio.Queue[FramePacket | None] = asyncio.Queue(maxsize=maxsize)

    async def put(self, packet: FramePacket) -> None:
        await self._queue.put(packet)

    async def close(self) -> None:
        await self._queue.put(None)  # sentinel

    async def __aiter__(self) -> AsyncIterator[FramePacket]:
        while True:
            packet = await self._queue.get()
            if packet is None:
                break
            yield packet
            self._queue.task_done()
