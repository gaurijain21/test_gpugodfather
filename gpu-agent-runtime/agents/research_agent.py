from __future__ import annotations

import random

from agents.base_agent import BaseAgent
from events.schemas import EventType, SecurityRiskLevel


class ResearchAgent(BaseAgent):
    agent_type = "research"
    model_name = "retrieval-reasoner-32b"

    async def execute(self):
        steps = [
            ("Expanding enterprise research query", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
            ("Retrieving indexed policy documents", EventType.TOOL_CALL, SecurityRiskLevel.LOW),
            ("Ranking citations by freshness and authority", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
            ("Fetching restricted archive requested approval", EventType.POLICY_BLOCKED, SecurityRiskLevel.MEDIUM),
            ("Synthesizing findings for downstream agents", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
        ]
        for message, event_type, risk in steps:
            yield {
                "message": message,
                "event_type": event_type,
                "risk": risk,
                "tokens": random.randint(160, 520),
                "progress": random.uniform(0.14, 0.24),
                "retrieval_hits": random.randint(8, 42),
            }

