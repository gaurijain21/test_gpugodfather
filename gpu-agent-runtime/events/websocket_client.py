from __future__ import annotations

import asyncio
import json
from typing import Any

import websockets
from rich.console import Console


class WebSocketEventClient:
    """Small reconnecting client for FastAPI WebSocket endpoints."""

    def __init__(self, url: str, console: Console, enabled: bool = True) -> None:
        self.url = url
        self.console = console
        self.enabled = enabled
        self._connection: Any | None = None
        self._lock = asyncio.Lock()

    async def send_json(self, payload: dict) -> None:
        if not self.enabled:
            return
        try:
            async with self._lock:
                if self._connection is None:
                    self._connection = await websockets.connect(self.url)
                    self.console.log(f"[green]WebSocket connected[/green] {self.url}")
                await self._connection.send(json.dumps(payload, default=str))
        except Exception as exc:
            self.console.log(f"[yellow]WebSocket unavailable, continuing locally:[/yellow] {exc}")
            await self.close()

    async def close(self) -> None:
        if self._connection is not None:
            try:
                await self._connection.close()
            finally:
                self._connection = None

