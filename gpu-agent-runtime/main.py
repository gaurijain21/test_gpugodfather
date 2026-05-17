from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

from events.event_stream import EventStream
from events.websocket_client import WebSocketEventClient
from orchestration.runtime_manager import RuntimeManager
from orchestration.task_queue import TaskQueue
from simulation.fake_enterprise_load import build_demo_tasks
from telemetry.cost_tracker import CostTracker
from telemetry.gpu_monitor import GPUMonitor
from telemetry.metrics import RuntimeMetrics


async def main() -> None:
    load_dotenv()
    console = Console()

    websocket_url = os.getenv("BACKEND_WS_URL", "ws://localhost:8000/ws/run")
    websocket_enabled = os.getenv("ENABLE_WEBSOCKET", "true").lower() == "true"
    max_concurrency = int(os.getenv("MAX_CONCURRENT_AGENTS", "4"))
    max_cost = float(os.getenv("MAX_AGENT_COST_USD", "0.25"))

    metrics = RuntimeMetrics()
    websocket_client = WebSocketEventClient(websocket_url, console, enabled=websocket_enabled)
    event_stream = EventStream(websocket_client, metrics, console)

    manager = RuntimeManager(
        task_queue=TaskQueue(build_demo_tasks()),
        event_stream=event_stream,
        gpu_monitor=GPUMonitor(),
        cost_tracker=CostTracker(),
        metrics=metrics,
        max_concurrent_agents=max_concurrency,
        max_agent_cost_usd=max_cost,
    )

    console.print(Panel.fit("GPU Agent Runtime starting", subtitle=websocket_url))
    summary = await manager.run_until_complete()
    await websocket_client.close()
    console.print(Panel.fit(str(summary), title="Runtime summary"))


if __name__ == "__main__":
    asyncio.run(main())

