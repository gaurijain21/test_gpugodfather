# GPU Agent Runtime

Python async runtime that simulates enterprise AI agents consuming GPU capacity, producing live telemetry, and streaming FastAPI-compatible events to an existing dashboard backend.

This repo is intentionally only the agent infrastructure layer:

```text
Frontend Dashboard
  -> FastAPI Backend
    -> gpu-agent-runtime
```

## Features

- Multiple concurrent AI agents for summarization, code generation, research, orchestration, and security scanning.
- Live event stream with `agent_started`, `model_reasoning`, `gpu_spike`, `tool_call`, `policy_blocked`, `task_completed`, and `cost_update`.
- WebSocket publishing to `ws://localhost:8000/ws/run` by default.
- Realistic fake telemetry for GPU utilization, VRAM, latency, token throughput, token usage, and cost.
- Runtime manager that launches agents, supervises concurrency, pauses/resumes work, terminates expensive agents, and emits final snapshots.
- Security simulation for suspicious tool calls, blocked shell execution, approval-required actions, and policy violations.

## Setup

```bash
cd gpu-agent-runtime
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python main.py
```

On macOS/Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## Configuration

Create `.env` from `.env.example`:

```env
BACKEND_WS_URL=ws://localhost:8000/ws/run
ENABLE_WEBSOCKET=true
MAX_CONCURRENT_AGENTS=4
MAX_AGENT_COST_USD=0.25
```

Set `ENABLE_WEBSOCKET=false` to run the simulator locally without a backend. Events still print to the terminal through Rich logging.

## Event Shape

Events are Pydantic models designed to be easy for a FastAPI backend to validate and forward:

```json
{
  "type": "model_reasoning",
  "timestamp": "2026-05-16T00:00:00Z",
  "run_id": "demo-run",
  "agent_id": "code-abc123",
  "agent_type": "code",
  "model": "codeforge-70b",
  "task_name": "Generate billing service refactor",
  "status": "running",
  "message": "Generating implementation patch",
  "progress": 0.42,
  "tokens_used": 1875,
  "estimated_cost_usd": 0.0184,
  "security_risk_level": "low",
  "gpu": {
    "gpu_name": "NVIDIA H100",
    "gpu_percent": 88,
    "vram_gb": 54.7,
    "total_vram_gb": 80.0,
    "inference_latency_ms": 41,
    "token_throughput": 390
  },
  "payload": {}
}
```

## Architecture

- `agents/` contains async agent types. Each agent owns task progress, status, security risk, token use, and cost.
- `telemetry/` simulates GPU sampling and enterprise cost tracking.
- `events/` contains Pydantic schemas, logging, and WebSocket publishing.
- `orchestration/` contains the task queue, scheduler, and central runtime manager.
- `simulation/` creates demo workloads and fake usage profiles.

The runtime manager is the control plane. It starts agents, supervises active work, applies cost controls, and emits final state. In a production system, this layer would also own tenant quotas, GPU pool placement, approvals, retries, and durable run history.

## Backend Integration

The runtime connects to:

```text
ws://localhost:8000/ws/run
```

Every emitted event is sent as JSON over the socket. If the backend is not running, the simulator continues locally and logs a warning instead of crashing, which is useful for demos.

## Demo Workloads

The default run creates five workloads:

- Document summarization
- Code generation
- Security scanning
- Retrieval research
- Multi-agent orchestration

To add a workload, update `simulation/fake_enterprise_load.py` or enqueue an `AgentTask` directly in `main.py`.

## Notes

This project simulates GPU telemetry and model behavior. It does not execute real model inference or shell commands. That keeps hackathon demos predictable while still exercising the backend and dashboard as if live agents were operating under enterprise controls.
