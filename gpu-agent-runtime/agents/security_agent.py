from __future__ import annotations

import random

from agents.base_agent import BaseAgent
from events.schemas import EventType, SecurityRiskLevel


class SecurityAgent(BaseAgent):
    agent_type = "security"
    model_name = "secops-guard-13b"

    async def execute(self):
        steps = [
            ("Inspecting tool-call intent", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
            ("Detected suspicious outbound network request", EventType.POLICY_BLOCKED, SecurityRiskLevel.HIGH),
            ("Scanning generated commands for destructive patterns", EventType.TOOL_CALL, SecurityRiskLevel.MEDIUM),
            ("Blocked shell command pending human approval", EventType.POLICY_BLOCKED, SecurityRiskLevel.CRITICAL),
            ("Producing incident annotation", EventType.MODEL_REASONING, SecurityRiskLevel.MEDIUM),
        ]
        for message, event_type, risk in steps:
            yield {
                "message": message,
                "event_type": event_type,
                "risk": risk,
                "tokens": random.randint(90, 360),
                "progress": random.uniform(0.14, 0.23),
                "policy": random.choice(["egress_control", "shell_safety", "data_loss_prevention"]),
            }

