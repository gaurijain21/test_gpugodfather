from __future__ import annotations

import random


def choose_gpu_profile(workload_type: str) -> str:
    if workload_type in {"code_generation", "multi_agent_orchestration"}:
        return random.choice(["h100", "a100"])
    if workload_type in {"document_summarization", "retrieval"}:
        return random.choice(["l40s", "a100", "t4"])
    if workload_type == "security_scanning":
        return random.choice(["l40s", "t4"])
    return "a100"

