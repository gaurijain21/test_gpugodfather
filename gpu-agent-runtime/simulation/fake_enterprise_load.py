from __future__ import annotations

from agents.base_agent import AgentTask
from simulation.fake_gpu_usage import choose_gpu_profile
from simulation.fake_token_usage import estimate_target_tokens


def build_demo_tasks() -> list[AgentTask]:
    specs = [
        ("Summarize M&A diligence packet", "document_summarization", "Create an executive summary with risk flags."),
        ("Generate billing service refactor", "code_generation", "Implement async invoice reconciliation changes."),
        ("Scan deployment automation", "security_scanning", "Review generated shell commands and network tools."),
        ("Research GPU vendor contract terms", "retrieval", "Find renewal risks and pricing clauses."),
        ("Coordinate incident response agents", "multi_agent_orchestration", "Route analysis between security and code agents."),
    ]
    return [
        AgentTask(
            name=name,
            workload_type=workload_type,
            prompt=prompt,
            target_tokens=estimate_target_tokens(workload_type),
            gpu_profile=choose_gpu_profile(workload_type),
            metadata={"tenant": "enterprise-demo", "priority": "high" if index < 2 else "normal"},
        )
        for index, (name, workload_type, prompt) in enumerate(specs)
    ]

