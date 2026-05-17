from __future__ import annotations

import asyncio

from agents.base_agent import BaseAgent


class Scheduler:
    """Applies simple GPU-aware control loops over active agents."""

    def __init__(self, max_concurrent_agents: int, max_agent_cost_usd: float) -> None:
        self.max_concurrent_agents = max_concurrent_agents
        self.max_agent_cost_usd = max_agent_cost_usd

    async def supervise(self, agents: dict[str, BaseAgent]) -> None:
        while any(agent.status.value in {"running", "paused", "queued"} for agent in agents.values()):
            expensive = [agent for agent in agents.values() if agent.estimated_cost > self.max_agent_cost_usd]
            for agent in expensive:
                await agent.terminate(f"Terminated because cost exceeded ${self.max_agent_cost_usd:.2f}")

            running = [agent for agent in agents.values() if agent.status.value == "running"]
            if len(running) > self.max_concurrent_agents:
                for agent in running[self.max_concurrent_agents :]:
                    await agent.pause()
            else:
                paused = [agent for agent in agents.values() if agent.status.value == "paused"]
                for agent in paused[: max(0, self.max_concurrent_agents - len(running))]:
                    await agent.resume()

            await asyncio.sleep(1.0)

