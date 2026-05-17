from __future__ import annotations

import random


def estimate_target_tokens(workload_type: str) -> int:
    ranges = {
        "document_summarization": (1200, 4500),
        "code_generation": (2500, 9000),
        "security_scanning": (800, 3200),
        "multi_agent_orchestration": (3500, 12000),
        "retrieval": (1000, 5000),
    }
    low, high = ranges.get(workload_type, (800, 3000))
    return random.randint(low, high)

