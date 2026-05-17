from __future__ import annotations

import random

from agents.base_agent import BaseAgent
from events.schemas import EventType, SecurityRiskLevel


class CodeAgent(BaseAgent):
    agent_type = "code"
    model_name = "codeforge-70b"

    async def execute(self):
        steps = [
            ("Planning repository changes", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
            ("Calling vector index for project patterns", EventType.TOOL_CALL, SecurityRiskLevel.LOW),
            ("Generating implementation patch", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
            ("Attempted shell execution requires approval", EventType.POLICY_BLOCKED, SecurityRiskLevel.HIGH),
            ("Running sandboxed unit-test simulation", EventType.TOOL_CALL, SecurityRiskLevel.MEDIUM),
            ("Preparing code review summary", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
        ]
        for message, event_type, risk in steps:
            yield {
                "message": message,
                "event_type": event_type,
                "risk": risk,
                "tokens": random.randint(220, 700),
                "progress": random.uniform(0.12, 0.2),
                "tool": "repo_analyzer" if event_type == EventType.TOOL_CALL else None,
            }

