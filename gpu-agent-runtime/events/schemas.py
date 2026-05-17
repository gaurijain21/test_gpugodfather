from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class EventType(str, Enum):
    AGENT_STARTED = "agent_started"
    MODEL_REASONING = "model_reasoning"
    GPU_SPIKE = "gpu_spike"
    TOOL_CALL = "tool_call"
    POLICY_BLOCKED = "policy_blocked"
    TASK_COMPLETED = "task_completed"
    COST_UPDATE = "cost_update"
    RUNTIME_CONTROL = "runtime_control"


class SecurityRiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @property
    def sort_order(self) -> int:
        return {"low": 0, "medium": 1, "high": 2, "critical": 3}[self.value]


class GPUTelemetry(BaseModel):
    gpu_name: str
    gpu_percent: int
    vram_gb: float
    total_vram_gb: float
    inference_latency_ms: int
    token_throughput: int


class AgentEvent(BaseModel):
    type: EventType
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    run_id: str = "demo-run"
    agent_id: str
    agent_type: str
    model: str
    task_name: str
    status: str
    message: str
    progress: float = Field(ge=0, le=1)
    tokens_used: int
    estimated_cost_usd: float
    security_risk_level: SecurityRiskLevel
    gpu: GPUTelemetry | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class AgentSnapshot(BaseModel):
    agent_id: str
    agent_type: str
    task_name: str
    status: str
    progress: float
    tokens_used: int
    estimated_cost_usd: float
    security_risk_level: SecurityRiskLevel

