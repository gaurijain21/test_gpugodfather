from __future__ import annotations

import asyncio

from agents.base_agent import AgentTask, BaseAgent
from agents.code_agent import CodeAgent
from agents.research_agent import ResearchAgent
from agents.security_agent import SecurityAgent
from agents.summarizer_agent import SummarizerAgent
from events.event_stream import EventStream
from events.schemas import EventType
from orchestration.scheduler import Scheduler
from orchestration.task_queue import TaskQueue
from telemetry.cost_tracker import CostTracker
from telemetry.gpu_monitor import GPUMonitor
from telemetry.metrics import RuntimeMetrics


class RuntimeManager:
    """Central coordinator for launching, throttling, and rerouting agents."""

    def __init__(
        self,
        task_queue: TaskQueue,
        event_stream: EventStream,
        gpu_monitor: GPUMonitor,
        cost_tracker: CostTracker,
        metrics: RuntimeMetrics,
        max_concurrent_agents: int = 4,
        max_agent_cost_usd: float = 0.25,
    ) -> None:
        self.task_queue = task_queue
        self.event_stream = event_stream
        self.gpu_monitor = gpu_monitor
        self.cost_tracker = cost_tracker
        self.metrics = metrics
        self.scheduler = Scheduler(max_concurrent_agents, max_agent_cost_usd)
        self.agents: dict[str, BaseAgent] = {}

    async def run_until_complete(self) -> dict:
        runners: list[asyncio.Task] = []
        while not self.task_queue.empty():
            task = await self.task_queue.get()
            agent = self._build_agent(task)
            self.agents[agent.id] = agent
            runners.append(asyncio.create_task(agent.run()))
            self.task_queue.task_done()

        supervisor = asyncio.create_task(self.scheduler.supervise(self.agents))
        await asyncio.gather(*runners)
        supervisor.cancel()
        await self._emit_runtime_summary()
        return self.metrics.summary()

    def _build_agent(self, task: AgentTask) -> BaseAgent:
        agent_cls: type[BaseAgent]
        if task.workload_type == "document_summarization":
            agent_cls = SummarizerAgent
        elif task.workload_type == "code_generation":
            agent_cls = CodeAgent
        elif task.workload_type == "security_scanning":
            agent_cls = SecurityAgent
        else:
            agent_cls = ResearchAgent
        return agent_cls(task, self.event_stream, self.gpu_monitor, self.cost_tracker, self.metrics)

    async def _emit_runtime_summary(self) -> None:
        for agent in self.agents.values():
            await agent.emit(
                EventType.RUNTIME_CONTROL,
                "Runtime manager finalized agent snapshot",
                payload={"snapshot": agent.snapshot().model_dump(mode="json"), "summary": self.metrics.summary()},
            )

