from __future__ import annotations

from datetime import datetime
from typing import Any

from agents import AGENTS

AUTONOMY_LEVELS = {
    1: "Assistant: agents only explain and suggest.",
    2: "Advisor: agents rank recommendations for the manager.",
    3: "Collaborator: agents prepare changes; a human must approve them.",
    4: "Supervised execution: agents may apply low-risk changes after approval rules.",
    5: "High autonomy: agents execute permitted routine actions; humans retain oversight.",
}


def run_orchestration(project: dict[str, Any], tasks: list[dict[str, Any]], level: int) -> list[dict[str, Any]]:
    """Run each specialist agent against the same project snapshot."""
    results = []
    for agent in AGENTS:
        item = agent(project, tasks)
        item["id"] = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}-{len(results)}"
        item["created_at"] = datetime.now().isoformat(timespec="seconds")
        item["autonomy_level"] = level
        item["status"] = "Pending review" if level >= 3 else "Recommendation only"
        results.append(item)
    return results
