from __future__ import annotations

import random
from dataclasses import dataclass

from events.schemas import GPUTelemetry


@dataclass(frozen=True)
class GPUProfile:
    name: str
    total_vram_gb: float
    base_utilization: tuple[int, int]
    latency_ms: tuple[int, int]
    throughput_tps: tuple[int, int]


class GPUMonitor:
    """Generates believable telemetry for different enterprise GPU classes."""

    def __init__(self) -> None:
        self.profiles = {
            "a100": GPUProfile("NVIDIA A100", 80.0, (55, 96), (35, 160), (90, 260)),
            "h100": GPUProfile("NVIDIA H100", 80.0, (45, 94), (18, 95), (160, 520)),
            "l40s": GPUProfile("NVIDIA L40S", 48.0, (38, 88), (50, 220), (70, 210)),
            "t4": GPUProfile("NVIDIA T4", 16.0, (25, 82), (90, 380), (24, 90)),
        }

    def sample(self, profile_name: str, progress: float) -> GPUTelemetry:
        profile = self.profiles.get(profile_name, self.profiles["a100"])
        utilization = random.randint(*profile.base_utilization)
        warmup_factor = 0.65 + min(progress, 0.35)
        vram = min(profile.total_vram_gb, random.uniform(0.34, 0.94) * profile.total_vram_gb * warmup_factor)
        return GPUTelemetry(
            gpu_name=profile.name,
            gpu_percent=utilization,
            vram_gb=round(vram, 2),
            total_vram_gb=profile.total_vram_gb,
            inference_latency_ms=random.randint(*profile.latency_ms),
            token_throughput=random.randint(*profile.throughput_tps),
        )

