from __future__ import annotations

import asyncio

from agents.base_agent import AgentTask


class TaskQueue:
    def __init__(self, tasks: list[AgentTask] | None = None) -> None:
        self._queue: asyncio.Queue[AgentTask] = asyncio.Queue()
        for task in tasks or []:
            self._queue.put_nowait(task)

    async def put(self, task: AgentTask) -> None:
        await self._queue.put(task)

    async def get(self) -> AgentTask:
        return await self._queue.get()

    def task_done(self) -> None:
        self._queue.task_done()

    def empty(self) -> bool:
        return self._queue.empty()

