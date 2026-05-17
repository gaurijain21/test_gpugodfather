from __future__ import annotations

from rich.console import Console

from events.schemas import AgentEvent
from events.websocket_client import WebSocketEventClient
from telemetry.metrics import RuntimeMetrics


class EventStream:
    """Publishes every runtime event to logs, metrics, and the backend socket."""

    def __init__(self, websocket_client: WebSocketEventClient, metrics: RuntimeMetrics, console: Console) -> None:
        self.websocket_client = websocket_client
        self.metrics = metrics
        self.console = console

    async def publish(self, event: AgentEvent) -> None:
        self.metrics.record_event(event)
        payload = event.model_dump(mode="json")
        self.console.log(
            f"[cyan]{event.type.value}[/cyan] {event.agent_id} "
            f"{event.progress:.0%} cost=${event.estimated_cost_usd:.4f} risk={event.security_risk_level.value}"
        )
        await self.websocket_client.send_json(payload)

