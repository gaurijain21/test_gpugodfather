from __future__ import annotations


class CostTracker:
    """Estimates blended GPU, token, and orchestration cost for live demos."""

    hourly_gpu_rates = {
        "a100": 3.4,
        "h100": 8.2,
        "l40s": 1.25,
        "t4": 0.45,
    }

    def estimate_cost(
        self,
        gpu_profile: str,
        tokens: int,
        elapsed_seconds: float,
        gpu_utilization: int,
    ) -> float:
        gpu_hour_cost = self.hourly_gpu_rates.get(gpu_profile, 2.0)
        utilization_multiplier = max(0.25, gpu_utilization / 100)
        gpu_cost = gpu_hour_cost * (elapsed_seconds / 3600) * utilization_multiplier
        token_cost = (tokens / 1000) * 0.0035
        orchestration_overhead = 0.002
        return gpu_cost + token_cost + orchestration_overhead

