from __future__ import annotations

import random

from agents.base_agent import BaseAgent
from events.schemas import EventType, SecurityRiskLevel


class SummarizerAgent(BaseAgent):
    agent_type = "summarizer"
    model_name = "summarizer-xl"

    async def execute(self):
        steps = [
            ("Chunking long enterprise document", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
            ("Compressing section-level summaries", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
            ("Checking summary for sensitive terms", EventType.TOOL_CALL, SecurityRiskLevel.LOW),
            ("Building executive brief", EventType.MODEL_REASONING, SecurityRiskLevel.LOW),
        ]
        for message, event_type, risk in steps:
            yield {
                "message": message,
                "event_type": event_type,
                "risk": risk,
                "tokens": random.randint(120, 460),
                "progress": random.uniform(0.18, 0.28),
                "compression_ratio": round(random.uniform(0.08, 0.22), 2),
            }

