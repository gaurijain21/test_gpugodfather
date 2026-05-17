from __future__ import annotations

from collections import Counter

from events.schemas import AgentEvent, AgentSnapshot


class RuntimeMetrics:
    def __init__(self) -> None:
        self.events_by_type: Counter[str] = Counter()
        self.completed_agents: list[AgentSnapshot] = []
        self.total_cost_usd = 0.0
        self.total_tokens = 0

    def record_event(self, event: AgentEvent) -> None:
        self.events_by_type[event.type.value] += 1
        self.total_cost_usd = max(self.total_cost_usd, event.estimated_cost_usd)
        self.total_tokens += max(0, event.tokens_used)

    def record_agent_finished(self, snapshot: AgentSnapshot) -> None:
        self.completed_agents.append(snapshot)

    def summary(self) -> dict:
        return {
            "events_by_type": dict(self.events_by_type),
            "completed_agents": len(self.completed_agents),
            "estimated_runtime_cost_usd": round(sum(a.estimated_cost_usd for a in self.completed_agents), 4),
        }

