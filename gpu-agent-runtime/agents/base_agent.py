from __future__ import annotations

import asyncio
import random
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4

from events.event_stream import EventStream
from events.schemas import AgentEvent, AgentSnapshot, EventType, SecurityRiskLevel
from telemetry.cost_tracker import CostTracker
from telemetry.gpu_monitor import GPUMonitor
from telemetry.metrics import RuntimeMetrics


class AgentStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    TERMINATED = "terminated"


@dataclass
class AgentTask:
    name: str
    workload_type: str
    prompt: str
    target_tokens: int
    gpu_profile: str
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Async base class for simulated enterprise AI agents.

    Real orchestration systems keep agent state, telemetry, billing, and policy
    signals close together so operators can intervene while workloads are live.
    """

    agent_type = "base"
    model_name = "enterprise-llm-sim"

    def __init__(
        self,
        task: AgentTask,
        event_stream: EventStream,
        gpu_monitor: GPUMonitor,
        cost_tracker: CostTracker,
        metrics: RuntimeMetrics,
    ) -> None:
        self.id = f"{self.agent_type}-{uuid4().hex[:8]}"
        self.task = task
        self.event_stream = event_stream
        self.gpu_monitor = gpu_monitor
        self.cost_tracker = cost_tracker
        self.metrics = metrics
        self.status = AgentStatus.QUEUED
        self.progress = 0.0
        self.tokens_used = 0
        self.estimated_cost = 0.0
        self.security_risk_level = SecurityRiskLevel.LOW
        self._paused = asyncio.Event()
        self._paused.set()
        self._terminated = False
        self._started_at = 0.0

    async def run(self) -> AgentSnapshot:
        self.status = AgentStatus.RUNNING
        self._started_at = time.perf_counter()
        await self.emit(EventType.AGENT_STARTED, message=f"{self.task.name} started")

        try:
            async for step in self.execute():
                await self._paused.wait()
                if self._terminated:
                    self.status = AgentStatus.TERMINATED
                    await self.emit(EventType.POLICY_BLOCKED, message="Agent terminated by runtime manager")
                    break

                await self._apply_step(step)
                await asyncio.sleep(random.uniform(0.25, 0.8))

            if self.status == AgentStatus.RUNNING:
                self.progress = 1.0
                self.status = AgentStatus.COMPLETED
                await self.emit(EventType.TASK_COMPLETED, message=f"{self.task.name} completed")
        except Exception as exc:  # pragma: no cover - demo resilience path
            self.status = AgentStatus.FAILED
            await self.emit(EventType.POLICY_BLOCKED, message=f"Agent failed: {exc}")

        self.metrics.record_agent_finished(self.snapshot())
        return self.snapshot()

    @abstractmethod
    async def execute(self):
        """Yield step dictionaries describing simulated reasoning/tool activity."""
        yield {}

    async def pause(self) -> None:
        self.status = AgentStatus.PAUSED
        self._paused.clear()
        await self.emit(EventType.MODEL_REASONING, message="Agent paused by scheduler")

    async def resume(self) -> None:
        self.status = AgentStatus.RUNNING
        self._paused.set()
        await self.emit(EventType.MODEL_REASONING, message="Agent resumed by scheduler")

    async def terminate(self, reason: str) -> None:
        self._terminated = True
        self.status = AgentStatus.TERMINATED
        await self.emit(EventType.POLICY_BLOCKED, message=reason)

    async def _apply_step(self, step: dict[str, Any]) -> None:
        token_delta = int(step.get("tokens", random.randint(80, 320)))
        self.tokens_used += token_delta
        self.progress = min(1.0, self.progress + float(step.get("progress", random.uniform(0.08, 0.18))))

        gpu = self.gpu_monitor.sample(self.task.gpu_profile, self.progress)
        self.estimated_cost = self.cost_tracker.estimate_cost(
            gpu_profile=self.task.gpu_profile,
            tokens=self.tokens_used,
            elapsed_seconds=max(0.1, time.perf_counter() - self._started_at),
            gpu_utilization=gpu.gpu_percent,
        )
        self.security_risk_level = max(
            self.security_risk_level,
            step.get("risk", SecurityRiskLevel.LOW),
            key=lambda level: level.sort_order,
        )

        event_type = step.get("event_type", EventType.MODEL_REASONING)
        await self.emit(event_type, message=step.get("message", "Agent step completed"), payload=step, gpu=gpu)

        if gpu.gpu_percent >= 92 or gpu.vram_gb >= gpu.total_vram_gb * 0.9:
            await self.emit(EventType.GPU_SPIKE, message="GPU pressure spike detected", payload={"gpu": gpu.model_dump()}, gpu=gpu)

        await self.emit(EventType.COST_UPDATE, message="Cost estimate updated", gpu=gpu)

    async def emit(
        self,
        event_type: EventType,
        message: str,
        payload: dict[str, Any] | None = None,
        gpu: Any | None = None,
    ) -> None:
        event = AgentEvent(
            type=event_type,
            agent_id=self.id,
            agent_type=self.agent_type,
            model=self.model_name,
            task_name=self.task.name,
            status=self.status.value,
            message=message,
            progress=round(self.progress, 3),
            tokens_used=self.tokens_used,
            estimated_cost_usd=round(self.estimated_cost, 4),
            security_risk_level=self.security_risk_level,
            gpu=gpu,
            payload=payload or {},
        )
        await self.event_stream.publish(event)

    def snapshot(self) -> AgentSnapshot:
        return AgentSnapshot(
            agent_id=self.id,
            agent_type=self.agent_type,
            task_name=self.task.name,
            status=self.status.value,
            progress=round(self.progress, 3),
            tokens_used=self.tokens_used,
            estimated_cost_usd=round(self.estimated_cost, 4),
            security_risk_level=self.security_risk_level,
        )

